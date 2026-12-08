"""Command-line demonstration for laboratory work 7, variant 6."""

from pathlib import Path

from core import clean_and_rank, order_ranks


def main() -> None:
    data_path = Path(__file__).with_name("sample_data.json")
    ranked = clean_and_rank(data_path, top=3)
    print("=== Рейтинг оплачених замовлень інтернет-магазину: варіант 6 ===")
    for row in ranked:
        print(
            f"#{row['id']} {row['customer']} | {row['city']} | "
            f"знижка={row['discount']:.2f} грн, надбавка={row['fee']:.2f} грн, "
            f"підсумок={row['total']:.2f} грн"
        )
    print(f"Усього в рейтингу: {len(ranked)}")
    print(f"Порядок OrderRank: {order_ranks(ranked)}")


if __name__ == "__main__":
    main()
