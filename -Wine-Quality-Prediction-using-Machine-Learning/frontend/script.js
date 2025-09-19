// frontend/script.js
document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('predict-form');
  const resultDiv = document.getElementById('result');
  const fillBtn = document.getElementById('fill-example');

  // Example known-good sample (from notebook)
  const example = [10.5,0.51,0.64,2.4,0.107,6,15,0.9973,3.09,0.66,11.8];

  fillBtn.addEventListener('click', (e) => {
    const inputs = form.querySelectorAll('input[type="number"]');
    inputs.forEach((inp, i) => {
      inp.value = example[i] ?? '';
    });
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    resultDiv.textContent = '';
    const inputs = Array.from(form.querySelectorAll('input[type="number"]'));
    const values = inputs.map(i => i.value.trim());

    // basic validation
    if (values.some(v => v === '')) {
      resultDiv.textContent = 'Please fill all 11 feature values.';
      return;
    }

    const numeric = values.map(v => Number(v));
    if (numeric.some(isNaN)) {
      resultDiv.textContent = 'All inputs must be valid numbers.';
      return;
    }

    resultDiv.textContent = 'Predicting...';

    try {
      const resp = await fetch('/predict', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({features: numeric})
});


      if (!resp.ok) {
        const err = await resp.json().catch(()=>({detail:'Server error'}));
        resultDiv.textContent = `Error: ${err.detail || 'Server error'}`;
        return;
      }

      const data = await resp.json();
      let html = `<strong>Prediction:</strong> ${data.prediction}`;
      if (data.probabilities) {
        // Show probability for each class if present
        try {
          const probs = data.probabilities[0]; // [[p0, p1]]
          html += `<div style="margin-top:8px"><small>Probability — Bad: ${probs[0].toFixed(3)}, Good: ${probs[1].toFixed(3)}</small></div>`;
        } catch {}
      }
      resultDiv.innerHTML = html;
    } catch (err) {
      resultDiv.textContent = 'Could not reach server. Make sure backend is running.';
    }
  });
});
