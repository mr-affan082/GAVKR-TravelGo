/**
 * TRAVELGO - Core Client Interactions
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Ensure all journey date pickers enforce minimum date = today
  const datePickers = document.querySelectorAll('input[type="date"].journey-date-input');
  const today = new Date().toISOString().split('T')[0];
  datePickers.forEach(input => {
    input.setAttribute('min', today);
    if (!input.value) {
      // Default to tomorrow
      const tomorrow = new Date();
      tomorrow.setDate(tomorrow.getDate() + 1);
      input.value = tomorrow.toISOString().split('T')[0];
    }
  });

  // 2. City swap handler
  const swapBtn = document.getElementById('btnSwapCities');
  if (swapBtn) {
    swapBtn.addEventListener('click', function () {
      const originSelect = document.getElementById('originSelect');
      const destSelect = document.getElementById('destSelect');
      if (originSelect && destSelect) {
        const temp = originSelect.value;
        originSelect.value = destSelect.value;
        destSelect.value = temp;
      }
    });
  }

  // 3. Passenger Counter Interactions
  const updatePassengerSummary = () => {
    const adults = parseInt(document.getElementById('inputAdults')?.value || 1);
    const teens = parseInt(document.getElementById('inputTeens')?.value || 0);
    const children = parseInt(document.getElementById('inputChildren')?.value || 0);
    const total = adults + teens + children;

    const summaryEl = document.getElementById('passengerSummaryText');
    if (summaryEl) {
      let parts = [`${adults} Adult${adults > 1 ? 's' : ''}`];
      if (teens > 0) parts.push(`${teens} Teen${teens > 1 ? 's' : ''}`);
      if (children > 0) parts.push(`${children} Child${children > 1 ? 'ren' : ''}`);
      summaryEl.textContent = parts.join(', ');
    }

    const totalInput = document.getElementById('totalPassengersInput');
    if (totalInput) totalInput.value = total;
  };

  document.querySelectorAll('.counter-btn').forEach(btn => {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      const targetId = this.getAttribute('data-target');
      const input = document.getElementById(targetId);
      if (!input) return;

      let val = parseInt(input.value || 0);
      const min = parseInt(input.getAttribute('min') || 0);
      const max = parseInt(input.getAttribute('max') || 10);

      if (this.classList.contains('btn-plus')) {
        if (val < max) input.value = val + 1;
      } else if (this.classList.contains('btn-minus')) {
        if (val > min) input.value = val - 1;
      }

      updatePassengerSummary();
    });
  });

  // Initialize passenger display
  updatePassengerSummary();

  // 4. Quick Date Buttons (Today, Tomorrow)
  document.querySelectorAll('.quick-date-btn').forEach(btn => {
    btn.addEventListener('click', function () {
      const offset = parseInt(this.getAttribute('data-offset') || 0);
      const targetInputId = this.getAttribute('data-input');
      const input = document.getElementById(targetInputId);
      if (input) {
        const d = new Date();
        d.setDate(d.getDate() + offset);
        input.value = d.toISOString().split('T')[0];
      }
    });
  });

  // 5. Print Ticket button
  const printBtn = document.getElementById('btnPrintTicket');
  if (printBtn) {
    printBtn.addEventListener('click', () => {
      window.print();
    });
  }
});
