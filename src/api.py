import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from agent import (
    answer_service,
    format_order_text,
    format_product,
    generate_marketing_copy,
    load_orders,
    load_products,
    query_order,
    recommend_products,
    search_products,
)
from logger import log_event
from session_store import append_session_message, create_session_id

PRODUCTS = load_products()
ORDERS = load_orders()
API_SESSION_ID = create_session_id()


class ApiHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/products":
            result = {"items": [format_product(item) for item in PRODUCTS]}
            log_event("api", "products", "", f"count={len(result['items'])}", API_SESSION_ID)
            return self.send_json(result)

        if parsed.path == "/api/orders":
            params = parse_qs(parsed.query)
            order_id = params.get("order_id", [""])[0]
            order = query_order(order_id, ORDERS) if order_id else None
            if not order:
                log_event("api", "order", order_id, "order not found", API_SESSION_ID)
                return self.send_json({"error": "order not found"}, status=404)
            summary = format_order_text(order)
            append_session_message(API_SESSION_ID, "user", order_id)
            append_session_message(API_SESSION_ID, "assistant", summary)
            log_event("api", "order", order_id, summary, API_SESSION_ID)
            return self.send_json({"item": order, "summary": summary, "session_id": API_SESSION_ID})

        return self.send_json({
            "message": "ok",
            "session_id": API_SESSION_ID,
            "endpoints": [
                "/api/products",
                "/api/search",
                "/api/recommend",
                "/api/marketing",
                "/api/service",
                "/api/orders?order_id=",
            ],
        })

    def do_POST(self):
        parsed = urlparse(self.path)
        data = self.read_json()
        query = str(data.get("query", "")).strip()

        if parsed.path == "/api/search":
            items = [format_product(item) for item in search_products(query, PRODUCTS)]
            append_session_message(API_SESSION_ID, "user", query)
            append_session_message(API_SESSION_ID, "assistant", f"search_items={len(items)}")
            log_event("api", "search", query, f"count={len(items)}", API_SESSION_ID)
            return self.send_json({"items": items, "session_id": API_SESSION_ID})

        if parsed.path == "/api/recommend":
            items = [format_product(item) for item in recommend_products(query, PRODUCTS)]
            append_session_message(API_SESSION_ID, "user", query)
            append_session_message(API_SESSION_ID, "assistant", f"recommend_items={len(items)}")
            log_event("api", "recommend", query, f"count={len(items)}", API_SESSION_ID)
            return self.send_json({"items": items, "session_id": API_SESSION_ID})

        if parsed.path == "/api/marketing":
            matches = search_products(query, PRODUCTS)
            if not matches:
                log_event("api", "marketing", query, "product not found", API_SESSION_ID)
                return self.send_json({"error": "product not found"}, status=404)
            result = generate_marketing_copy(matches[0])
            append_session_message(API_SESSION_ID, "user", query)
            append_session_message(API_SESSION_ID, "assistant", result["description"])
            log_event("api", "marketing", query, result["description"], API_SESSION_ID)
            return self.send_json({**result, "session_id": API_SESSION_ID})

        if parsed.path == "/api/service":
            reply = answer_service(query)
            append_session_message(API_SESSION_ID, "user", query)
            append_session_message(API_SESSION_ID, "assistant", reply)
            log_event("api", "service", query, reply, API_SESSION_ID)
            return self.send_json({"reply": reply, "session_id": API_SESSION_ID})

        return self.send_json({"error": "not found"}, status=404)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


def main():
    server = HTTPServer(("127.0.0.1", 8001), ApiHandler)
    print("API server running at http://127.0.0.1:8001")
    server.serve_forever()


if __name__ == "__main__":
    main()
