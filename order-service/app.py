import os
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# Reads INVENTORY_URL from Render env vars, falls back to Docker Compose service name locally
INVENTORY_URL = os.environ.get("INVENTORY_URL", "http://inventory-service:5001")

@app.route('/order', methods=['POST'])
def place_order():
    data = request.get_json()
    product = data.get('product')
    quantity = data.get('quantity')

    if not product or not isinstance(quantity, int) or quantity <= 0:
        return jsonify({
            "message": "Valid product and positive quantity required"
        }), 400

    try:
        # Synchronous request to Inventory Service
        response = requests.get(
            f"{INVENTORY_URL}/inventory/{product}",
            timeout=5
        )
        # Wait for Inventory Service response
        if response.status_code != 200:
            return jsonify({
                "message": "Product not found"
            }), 404

        inventory_data = response.json()
        available = inventory_data["available_quantity"]

        if available >= quantity:
            return jsonify({
                "order_status": "Confirmed",
                "product": product,
                "quantity": quantity,
                "message": "Order placed successfully"
            }), 200
        else:
            return jsonify({
                "order_status": "Rejected",
                "message": "Insufficient stock",
                "available_quantity": available
            }), 409

    except requests.exceptions.RequestException:
        return jsonify({
            "message": "Inventory Service unavailable"
        }), 503

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
