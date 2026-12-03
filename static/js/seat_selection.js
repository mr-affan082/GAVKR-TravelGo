/**
 * TRAVELGO - Interactive Seat Selection Engine
 */

document.addEventListener('DOMContentLoaded', function () {
  const seatGrid = document.getElementById('seatGridContainer');
  if (!seatGrid) return;

  const totalRequiredSeats = parseInt(seatGrid.getAttribute('data-total-passengers') || 1);
  const adultsCount = parseInt(seatGrid.getAttribute('data-adults') || 1);
  const teensCount = parseInt(seatGrid.getAttribute('data-teens') || 0);
  const childrenCount = parseInt(seatGrid.getAttribute('data-children') || 0);

  const adultFare = parseFloat(seatGrid.getAttribute('data-adult-fare') || 0);
  const teenFare = parseFloat(seatGrid.getAttribute('data-teen-fare') || 0);
  const childFare = parseFloat(seatGrid.getAttribute('data-child-fare') || 0);
  const serviceFee = parseFloat(seatGrid.getAttribute('data-service-fee') || 35);

  let selectedSeats = []; // Array of { id, seatNumber }

  const counterBadge = document.getElementById('selectedSeatsCountBadge');
  const seatsListDisplay = document.getElementById('selectedSeatsListDisplay');
  const hiddenSeatsInput = document.getElementById('hiddenSeatsInput');
  const btnContinue = document.getElementById('btnContinueToPassengers');
  const seatProgressText = document.getElementById('seatProgressText');
  const liveTotalEl = document.getElementById('liveGrandTotal');

  function updateSeatUI() {
    // 1. Counter badge
    if (counterBadge) {
      counterBadge.textContent = `${selectedSeats.length} / ${totalRequiredSeats} Selected`;
      if (selectedSeats.length === totalRequiredSeats) {
        counterBadge.className = 'badge bg-success px-3 py-2 fs-6';
      } else {
        counterBadge.className = 'badge bg-primary px-3 py-2 fs-6';
      }
    }

    // 2. Seat list tags
    if (seatsListDisplay) {
      if (selectedSeats.length === 0) {
        seatsListDisplay.innerHTML = '<span class="text-muted fst-italic">No seats selected yet. Click on available seats in the map.</span>';
      } else {
        seatsListDisplay.innerHTML = selectedSeats.map(s => 
          `<span class="badge bg-light text-primary border border-primary px-2 py-1 me-1 mb-1 fs-6 font-monospace">${s.seatNumber}</span>`
        ).join('');
      }
    }

    // 3. Hidden input
    if (hiddenSeatsInput) {
      hiddenSeatsInput.value = selectedSeats.map(s => s.id).join(',');
    }

    // 4. Progress notice
    if (seatProgressText) {
      const remaining = totalRequiredSeats - selectedSeats.length;
      if (remaining > 0) {
        seatProgressText.textContent = `Please select ${remaining} more seat${remaining > 1 ? 's' : ''} to continue.`;
        seatProgressText.className = 'text-warning small fw-bold';
      } else {
        seatProgressText.textContent = `All ${totalRequiredSeats} seats selected! You can now proceed.`;
        seatProgressText.className = 'text-success small fw-bold';
      }
    }

    // 5. Calculate live grand total
    if (liveTotalEl) {
      if (selectedSeats.length === 0) {
        liveTotalEl.textContent = '₹0';
      } else {
        // Base calculation proportional to passenger categories
        const subtotal = (adultsCount * adultFare) + (teensCount * teenFare) + (childrenCount * childFare);
        const total = subtotal + serviceFee;
        liveTotalEl.textContent = `₹${total.toFixed(2)}`;
      }
    }

    // 6. Enable or disable continue button
    if (btnContinue) {
      btnContinue.disabled = (selectedSeats.length !== totalRequiredSeats);
    }
  }

  // Seat Click Handler
  document.querySelectorAll('.seat-item').forEach(seatEl => {
    seatEl.addEventListener('click', function () {
      if (this.classList.contains('booked')) {
        return; // cannot select booked seats
      }

      const seatId = this.getAttribute('data-seat-id');
      const seatNumber = this.getAttribute('data-seat-number');

      const existingIndex = selectedSeats.findIndex(s => s.id === seatId);

      if (existingIndex > -1) {
        // Deselect
        selectedSeats.splice(existingIndex, 1);
        this.classList.remove('selected');
      } else {
        // Check capacity limit
        if (selectedSeats.length >= totalRequiredSeats) {
          alert(`You have already selected ${totalRequiredSeats} seats for your ${totalRequiredSeats} passenger(s). Deselect a seat to pick another.`);
          return;
        }
        selectedSeats.push({ id: seatId, seatNumber: seatNumber });
        this.classList.add('selected');
      }

      updateSeatUI();
    });
  });

  // Initial render
  updateSeatUI();
});
