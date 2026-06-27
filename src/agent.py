import json
from pathlib import Path

from llm import LLMClient

BASE_DIR = Path(__file__).resolve().parent.parent
PRODUCTS_FILE = BASE_DIR / "data" / "products.json"
ORDERS_FILE = BASE_DIR / "data" / "orders.json"

SERVICE_FAQ = {
    "退货": "支持7天无理由退货。请先提供订单号，我们会引导你完成退货申请。",
    "退款": "退款会在审核通过后原路返回，到账时间通常取决于支付渠道。",
    "发票": "如需开具发票，请提供订单号、发票抬头和税号信息。",
    "物流": "你可以提供订单号查询物流状态；如果已发货，我们会返回快递公司和运单号。",
    "支付": "如果支付失败，建议先确认余额或支付通道状态，再重新下单。",
}

llm_client = LLMClient()


def load_products():
    with PRODUCTS_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_orders():
    with ORDERS_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def build_search_text(product):
    return " ".join(
        [
            product["name"],
            product["category"],
            product["description"],
            " ".join(product["tags"]),
            " ".join(product["features"]),
        ]
    ).lower()


def extract_budget(query):
    digits = "".join(ch if ch.isdigit() else " " for ch in query)
    values = [int(part) for part in digits.split() if part.isdigit()]
    return max(values) if values else None


def search_products(query, products):
    words = [word.strip().lower() for word in query.split() if word.strip()]
    budget = extract_budget(query)
    results = []

    for product in products:
        haystack = build_search_text(product)
        score = sum(1 for word in words if word in haystack)

        if budget is not None and product["price"] <= budget:
            score += 2

        if score > 0:
            results.append((score, product))

    results.sort(key=lambda item: (-item[0], item[1]["price"]))
    return [product for _, product in results]


def recommend_products(query, products, limit=3):
    matches = search_products(query, products)
    if matches:
        return matches[:limit]

    budget = extract_budget(query)
    if budget is not None:
        affordable = [product for product in products if product["price"] <= budget]
        if affordable:
            return sorted(affordable, key=lambda item: item["price"])[:limit]

    return sorted(products, key=lambda item: item["price"])[:limit]


def generate_marketing_copy(product):
    prompt = (
        f"请为以下商品生成电商营销文案。商品名：{product['name']}；分类：{product['category']}；"
        f"特点：{'、'.join(product['features'])}；描述：{product['description']}。"
        "请输出简洁的标题、一组卖点和一段详情文案。"
    )
    llm_text = llm_client.generate("你是电商运营文案助手。", prompt)
    if llm_text:
        return {
            "title": f"{product['name']}｜AI文案生成",
            "selling_points": [line.strip("- ") for line in llm_text.splitlines() if line.strip()][:3] or [llm_text],
            "description": llm_text,
            "source": "llm",
        }

    features = "、".join(product["features"][:3])
    return {
        "title": f"{product['name']}｜{product['category']}热门推荐",
        "selling_points": [
            f"核心亮点：{features}",
            f"适用人群：适合关注{product['tags'][0]}场景的用户",
            f"价格优势：当前参考价 {product['price']} 元",
        ],
        "description": f"{product['name']}，{product['description']} 核心配置包括{features}，适合电商详情页和活动推广使用。",
        "source": "rule",
    }


def format_product(product):
    return {
        "id": product["id"],
        "name": product["name"],
        "category": product["category"],
        "price": product["price"],
        "tags": "、".join(product["tags"]),
        "features": "、".join(product["features"]),
        "description": product["description"],
    }


def format_product_text(product):
    item = format_product(product)
    return (
        f"- {item['name']}（{item['category']}）\n"
        f"  价格：{item['price']} 元\n"
        f"  标签：{item['tags']}\n"
        f"  特点：{item['features']}\n"
        f"  简介：{item['description']}"
    )


def answer_question(query, products):
    recommendations = recommend_products(query, products)
    lines = ["我为你找到了这些商品："]
    lines.extend(format_product_text(product) for product in recommendations)
    return "\n".join(lines)


def query_order(order_id, orders):
    normalized = order_id.strip().upper()
    for order in orders:
        if order["order_id"].upper() == normalized:
            return order
    return None


def format_order_text(order):
    tracking = f"{order['carrier']} / {order['tracking_no']}" if order["tracking_no"] else "暂无运单号"
    return (
        f"订单号：{order['order_id']}\n"
        f"客户：{order['customer']}\n"
        f"商品：{order['product_name']}\n"
        f"金额：{order['amount']} 元\n"
        f"状态：{order['status']}\n"
        f"物流：{tracking}"
    )


def answer_service(query):
    llm_text = llm_client.generate("你是电商客服助手。", f"请回答这个电商客服问题：{query}")
    if llm_text:
        return llm_text

    lowered = query.strip()
    for keyword, reply in SERVICE_FAQ.items():
        if keyword in lowered:
            return reply
    return "可以咨询退货、退款、发票、物流、支付等问题，也可以直接提供订单号查询订单。"
