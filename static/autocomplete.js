document.addEventListener('DOMContentLoaded', () => {
  const input = document.getElementById('ticker');
  const suggestionsList = document.getElementById('suggestions');

  fetch('/static/stocks.json')
    .then(response => response.json())
    .then(stocks => {
      input.addEventListener('input', () => {
        const query = input.value.toLowerCase();
        suggestionsList.innerHTML = '';

        if (!query) return;

        const matches = stocks.filter(stock =>
          stock.name.toLowerCase().includes(query) ||
          stock.symbol.toLowerCase().includes(query)
        ).slice(0, 10); // Limit suggestions

        matches.forEach(match => {
          const item = document.createElement('li');
          item.classList.add('suggestion-item');
          item.textContent = `${match.name} (${match.symbol})`;
          item.dataset.symbol = match.symbol;

          item.addEventListener('click', () => {
            input.value = match.symbol;
            suggestionsList.innerHTML = '';
          });

          suggestionsList.appendChild(item);
        });
      });

      // Hide suggestions when clicking outside
      document.addEventListener('click', (e) => {
        if (!suggestionsList.contains(e.target) && e.target !== input) {
          suggestionsList.innerHTML = '';
        }
      });
    })
    .catch(err => {
      console.error("❌ Failed to load stocks.json:", err);
    });
});

