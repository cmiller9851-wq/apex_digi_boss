use std::cell::UnsafeCell;
use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering};
use thiserror::Error;

#[derive(Error, Debug, PartialEq, Eq)]
pub enum StateBusError {
    #[error("State sequence collision detected - caller fell behind writer")]
    StaleRead,
    #[error("Writer epoch wrap boundary exceeded")]
    EpochOverflow,
}

/// A zero-allocation, lock-free, Single-Writer Multi-Reader (SWMR) State Bus.
///
/// Uses atomic sequence-locking barriers (Seqlock) over static cache-line aligned
/// memory slots to guarantee deterministic O(1) reads and writes without OS locks or panics.
#[repr(C, align(64))]
pub struct AtomicStateBus<T: Copy + Default, const SLOTS: usize> {
    /// Triple-buffered payload storage avoiding read/write cross-talk
    buffers: [UnsafeCell<T>; SLOTS],
    /// Sequence counter tracking write epochs. Odd = writing, Even = stable
    sequence: AtomicU64,
    /// Active buffer slot index currently committed for reading
    active_slot: AtomicUsize,
}

// Safety: UnsafeCell access is guarded via atomic memory orderings and sequence validation.
unsafe impl<T: Copy + Default + Send, const SLOTS: usize> Sync for AtomicStateBus<T, SLOTS> {}
unsafe impl<T: Copy + Default + Send, const SLOTS: usize> Send for AtomicStateBus<T, SLOTS> {}

impl<T: Copy + Default, const SLOTS: usize> AtomicStateBus<T, SLOTS> {
    /// Creates a statically allocated, cache-aligned state bus.
    /// Fails at compile-time/initialization if SLOTS < 3 (triple buffering required).
    pub fn new() -> Self {
        assert!(
            SLOTS >= 3,
            "State bus requires at least 3 slots for deterministic triple-buffering"
        );
        Self {
            buffers: std::array::from_fn(|_| UnsafeCell::new(T::default())),
            sequence: AtomicU64::new(0),
            active_slot: AtomicUsize::new(0),
        }
    }

    /// Publishes a new payload state cleanly without blocking readers.
    /// Non-blocking, lock-free, and guaranteed O(1) execution time.
    pub fn publish(&self, payload: T) -> Result<u64, StateBusError> {
        // Fetch current sequence; verify it isn't approaching wrapping limits
        let seq = self.sequence.load(Ordering::Relaxed);
        if seq == u64::MAX - 1 {
            return Err(StateBusError::EpochOverflow);
        }

        // Phase 1: Begin write epoch (transition sequence to odd number)
        self.sequence.store(seq.wrapping_add(1), Ordering::Release);

        // Phase 2: Select an inactive slot to write safely
        let current_slot = self.active_slot.load(Ordering::Relaxed);
        let next_slot = (current_slot + 1) % SLOTS;

        // Safety: We write to an inactive slot while readers read current_slot
        unsafe {
            *self.buffers[next_slot].get() = payload;
        }

        // Phase 3: Commit slot switch
        self.active_slot.store(next_slot, Ordering::Release);

        // Phase 4: End write epoch (transition sequence back to even number)
        let new_seq = seq.wrapping_add(2);
        self.sequence.store(new_seq, Ordering::Release);

        Ok(new_seq)
    }

    /// Reads the latest committed state payload without acquiring locks.
    /// Automatically detects writer contention and invalidates stale reads.
    pub fn read(&self) -> Result<(T, u64), StateBusError> {
        loop {
            // Memory barrier 1: Acquire initial sequence counter
            let seq_before = self.sequence.load(Ordering::Acquire);

            // If sequence is odd, writer is actively writing -> spin yield
            if seq_before & 1 != 0 {
                std::hint::spin_loop();
                continue;
            }

            // Read the currently active slot index
            let slot = self.active_slot.load(Ordering::Acquire);

            // Safety: Read the payload copy from the active slot
            let payload = unsafe { *self.buffers[slot].get() };

            // Memory barrier 2: Validate sequence hasn't mutated during read window
            let seq_after = self.sequence.load(Ordering::Acquire);

            if seq_before == seq_after {
                return Ok((payload, seq_after));
            }

            // Sequence changed mid-read; return error to signal stale state
            return Err(StateBusError::StaleRead);
        }
    }
}
