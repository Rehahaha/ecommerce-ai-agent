from agent import (
    answer_question,
    answer_service,
    format_order_text,
    format_product_text,
    generate_marketing_copy,
    load_orders,
    load_products,
    query_order,
    recommend_products,
    search_products,
)
from logger import log_event
from session_store import append_session_message, create_session_id


def main():
    products = load_products()
    orders = load_orders()
    session_id = create_session_id()

    menu = """
E-commerce AI Agent Demo
1. 商品问答/搜索
2. 智能推荐
3. 生成营销文案
4. 订单查询
5. 客服问答
6. 退出
""".strip()

    print(f"当前会话：{session_id}")

    while True:
        print("\n" + menu)
        choice = input("请选择功能编号：").strip()

        if choice == "1":
            query = input("请输入你的商品问题或关键词：").strip()
            result = answer_question(query, products)
            append_session_message(session_id, "user", query)
            append_session_message(session_id, "assistant", result)
            log_event("cli", "search", query, result, session_id)
            print(result)
        elif choice == "2":
            query = input("请输入你的需求，例如：3000元以内 学生 办公：").strip()
            recommendations = recommend_products(query, products)
            result = "\n".join(format_product_text(product) for product in recommendations)
            append_session_message(session_id, "user", query)
            append_session_message(session_id, "assistant", result)
            log_event("cli", "recommend", query, result, session_id)
            print("推荐结果：")
            print(result)
        elif choice == "3":
            query = input("请输入商品关键词，例如：咖啡机：").strip()
            matches = search_products(query, products)
            if not matches:
                print("没有找到对应商品，无法生成营销文案。")
                continue

            copy = generate_marketing_copy(matches[0])
            result = f"标题：{copy['title']}\n卖点：" + "\n".join(f"- {point}" for point in copy["selling_points"]) + f"\n详情文案：{copy['description']}"
            append_session_message(session_id, "user", query)
            append_session_message(session_id, "assistant", result)
            log_event("cli", "marketing", query, result, session_id)
            print("生成结果：")
            print(result)
        elif choice == "4":
            order_id = input("请输入订单号，例如：ORD20260428001：").strip()
            order = query_order(order_id, orders)
            result = format_order_text(order) if order else "未找到该订单。"
            append_session_message(session_id, "user", order_id)
            append_session_message(session_id, "assistant", result)
            log_event("cli", "order", order_id, result, session_id)
            print(result)
        elif choice == "5":
            query = input("请输入客服问题，例如：退款、发票、物流：").strip()
            result = answer_service(query)
            append_session_message(session_id, "user", query)
            append_session_message(session_id, "assistant", result)
            log_event("cli", "service", query, result, session_id)
            print(result)
        elif choice == "6":
            print("已退出。")
            break
        else:
            print("无效输入，请重新选择。")


if __name__ == "__main__":
    main()
