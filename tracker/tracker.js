// Lightweight JS Tracker for User Events
(function() {
  // Function to send event to backend
  window.trackEvent = function(eventType, productId, userId = null) {
    const eventData = {
      event_type: eventType,
      product_id: productId,
      user_id: userId,
      timestamp: Date.now()
    };

    fetch('http://localhost:8000/track_event', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(eventData)
    })
    .then(response => response.json())
    .then(data => console.log('Event sent:', data))
    .catch(error => console.error('Error sending event:', error));
  };

  // Example usage: Automatically track view_product on page load if product_id is in URL or data attribute
  document.addEventListener('DOMContentLoaded', function() {
    const productId = document.body.getAttribute('data-product-id');
    if (productId) {
      trackEvent('view_product', productId);
    }
  });

  // You can also call trackEvent('add_to_cart', 'prod123', 'user456') manually
})();
