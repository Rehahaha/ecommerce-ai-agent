import html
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
from session_store import append_session_message, create_session_id, load_session

PRODUCTS = load_products()
ORDERS = load_orders()
WEB_SESSION_ID = create_session_id()


def esc(value):
    return html.escape(value, quote=True)


def render_page(content, query="", mode="search"):
    safe_query = esc(query)
    return f"""<!DOCTYPE html>
<html lang='zh-CN'>
<head>
  <meta charset='UTF-8'>
  <meta name='viewport' content='width=device-width, initial-scale=1.0'>
  <title>E-commerce AI Agent</title>
  <style>
    body {{ font-family: Arial, sans-serif; background: #f5f7fb; margin: 0; padding: 24px; color: #1f2937; }}
    .container {{ max-width: 1080px; margin: 0 auto; }}
    .card {{ background: #fff; border-radius: 14px; padding: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.06); margin-bottom: 20px; }}
    h1, h2, h3 {{ margin-top: 0; }}
    form {{ display: grid; gap: 12px; }}
    input, select, button {{ padding: 12px; border-radius: 10px; border: 1px solid #d1d5db; font-size: 14px; }}
    button {{ background: #2563eb; color: white; border: none; cursor: pointer; }}
    button:hover {{ background: #1d4ed8; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; }}
    .item {{ border: 1px solid #e5e7eb; border-radius: 12px; padding: 16px; background: #fcfcfd; }}
    .muted {{ color: #6b7280; font-size: 13px; }}
    .price {{ color: #dc2626; font-weight: bold; margin: 8px 0; }}
    ul {{ padding-left: 18px; }}
    pre {{ white-space: pre-wrap; background: #f9fafb; border-radius: 10px; padding: 12px; }}
    .nav a {{ margin-right: 12px; color: #2563eb; text-decoration: none; }}
    .history {{ max-height: 300px; overflow: auto; }}
  </style>
</head>
<body>
  <div class='container'>
    <div class='card'>
      <div class='nav'>
        <a href='/'>Agent</a>
        <a href='/admin'>Admin</a>
      </div>
      <h1>电商 AI Agent</h1>
      <p class='muted'>支持商品搜索、智能推荐、营销文案生成、订单查询、客服问答。</p>
      <p class='muted'>当前会话：{WEB_SESSION_ID}</p>
      <form method='post'>
        <select name='mode'>
          <option value='search' {'selected' if mode == 'search' else ''}>商品问答/搜索</option>
          <option value='recommend' {'selected' if mode == 'recommend' else ''}>智能推荐</option>
          <option value='marketing' {'selected' if mode == 'marketing' else ''}>营销文案生成</option>
          <option value='order' {'selected' if mode == 'order' else ''}>订单查询</option>
          <option value='service' {'selected' if mode == 'service' else ''}>客服问答</option>
        </select>
        <input name='query' value='{safe_query}' placeholder='例如：耳机 运动 / 3000元以内 学生 办公 / 咖啡机 / ORD20260428001 / 退款'>
        <button type='submit'>立即执行</button>
      </form>
    </div>
    {content}
  </div>
</body>
</html>"""


def render_products(title, products):
    cards = []
    for product in products:
        item = format_product(product)
        cards.append(
            f"""
            <div class='item'>
              <h3>{esc(item['name'])}</h3>
              <div class='muted'>{esc(item['category'])}</div>
              <div class='price'>￥{item['price']}</div>
              <div><strong>标签：</strong>{esc(item['tags'])}</div>
              <div><strong>特点：</strong>{esc(item['features'])}</div>
              <p>{esc(item['description'])}</p>
            </div>
            """
        )
    return f"<div class='card'><h2>{esc(title)}</h2><div class='grid'>{''.join(cards)}</div></div>"


def render_marketing(product):
    copy = generate_marketing_copy(product)
    points = "".join(f"<li>{esc(point)}</li>" for point in copy["selling_points"])
    source = "大模型" if copy.get("source") == "llm" else "规则"
    return f"""
    <div class='card'>
      <h2>营销文案结果</h2>
      <p class='muted'>生成来源：{source}</p>
      <p><strong>标题：</strong>{esc(copy['title'])}</p>
      <div><strong>卖点：</strong><ul>{points}</ul></div>
      <p><strong>详情文案：</strong>{esc(copy['description'])}</p>
    </div>
    """


def render_text_card(title, text):
    return f"<div class='card'><h2>{esc(title)}</h2><pre>{esc(text)}</pre></div>"


def render_history():
    items = load_session(WEB_SESSION_ID)[-10:]
    if not items:
        return "<div class='card'><h2>最近会话</h2><p>暂无记录。</p></div>"
    rows = "".join(
        f"<div class='item'><div class='muted'>{esc(item['timestamp'])} · {esc(item['role'])}</div><div>{esc(item['content'])}</div></div>"
        for item in items
    )
    return f"<div class='card history'><h2>最近会话</h2>{rows}</div>"


def render_admin():
    shipped = sum(1 for order in ORDERS if order['status'] == '已发货')
    pending = sum(1 for order in ORDERS if order['status'] == '待发货')
    signed = sum(1 for order in ORDERS if order['status'] == '已签收')
    total_sales = sum(order['amount'] for order in ORDERS)
    content = f"""
    <div class='grid'>
      <div class='card'><h2>商品数</h2><p>{len(PRODUCTS)}</p></div>
      <div class='card'><h2>订单数</h2><p>{len(ORDERS)}</p></div>
      <div class='card'><h2>总销售额</h2><p>￥{total_sales}</p></div>
      <div class='card'><h2>已发货 / 待发货 / 已签收</h2><p>{shipped} / {pending} / {signed}</p></div>
    </div>
    {render_history()}
    """
    return render_page(content, mode="search")


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/admin":
            return self._send_html(render_admin())
        html = render_page("<div class='card'><p>请输入需求后开始使用。</p></div>" + render_history())
        self._send_html(html)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        params = parse_qs(body)
        mode = params.get("mode", ["search"])[0]
        query = params.get("query", [""])[0].strip()

        if not query:
            html_page = render_page("<div class='card'><p>请输入关键词后再执行。</p></div>" + render_history(), query, mode)
            return self._send_html(html_page)

        if mode == "marketing":
            matches = search_products(query, PRODUCTS)
            if not matches:
                result_text = "没有找到对应商品，无法生成营销文案。"
                content = render_text_card("营销文案结果", result_text)
            else:
                copy = generate_marketing_copy(matches[0])
                result_text = copy["description"]
                content = render_marketing(matches[0])
        elif mode == "recommend":
            products = recommend_products(query, PRODUCTS)
            result_text = "\n".join(item["name"] for item in products)
            content = render_products("推荐结果", products)
        elif mode == "order":
            order = query_order(query, ORDERS)
            result_text = format_order_text(order) if order else "未找到该订单。"
            content = render_text_card("订单查询结果", result_text)
        elif mode == "service":
            result_text = answer_service(query)
            content = render_text_card("客服答复", result_text)
        else:
            products = search_products(query, PRODUCTS) or recommend_products(query, PRODUCTS)
            result_text = "\n".join(item["name"] for item in products)
            content = render_products("搜索结果", products)

        append_session_message(WEB_SESSION_ID, "user", query)
        append_session_message(WEB_SESSION_ID, "assistant", result_text)
        log_event("web", mode, query, result_text, WEB_SESSION_ID)
        self._send_html(render_page(content + render_history(), query, mode))

    def log_message(self, format, *args):
        return

    def _send_html(self, html_text):
        data = html_text.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    server = HTTPServer(("127.0.0.1", 8000), AppHandler)
    print("Web UI running at http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()
