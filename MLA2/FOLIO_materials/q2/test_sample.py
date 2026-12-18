import argparse
import json

from pipeline import SOLVER_TIMEOUT_MS, check_entailment, convert_with_kit, read_json


def main():
    parser = argparse.ArgumentParser(description="只读测试一条 Q2 公式，不写回结果文件。")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--id", type=int, help="从 results.json 读取指定样本，默认 1")
    group.add_argument("--example", action="store_true", help="运行自带的第 0 条教学示例")
    args = parser.parse_args()

    if args.example:
        record = read_json("result_example.json")
    else:
        sample_id = 1 if args.id is None else args.id
        if not 1 <= sample_id <= 50:
            parser.error("--id 必须是 1 到 50 的整数")
        record = next((row for row in read_json("results.json") if row["id"] == sample_id), None)
        if record is None:
            parser.error(f"results.json 中没有 id={sample_id} 的记录")

    sample_id = record["id"]
    premises_fol = record.get("premises_fol")
    conclusion_fol = record.get("conclusion_fol")
    if (
        not isinstance(premises_fol, list)
        or not premises_fol
        or not all(isinstance(text, str) and text.strip() for text in premises_fol)
        or not isinstance(conclusion_fol, str)
        or not conclusion_fol.strip()
    ):
        parser.error(f"样本 {sample_id} 缺少公式，请先填写 premises_fol 和 conclusion_fol")

    try:
        premises, query = convert_with_kit(premises_fol, conclusion_fol)
        prediction, details = check_entailment(premises, query, SOLVER_TIMEOUT_MS)
    except Exception as error:
        parser.exit(1, f"样本 {sample_id} 测试失败：{type(error).__name__}: {error}\n")

    print(json.dumps(
        {
            "id": sample_id,
            "premises_fol": premises_fol,
            "conclusion_fol": conclusion_fol,
            "prediction": prediction,
            "z3": details,
        },
        ensure_ascii=False,
        indent=2,
    ))

    if args.example and (prediction != record["prediction"] or details != record["z3"]):
        parser.exit(1, "教学示例未通过：标签或 Z3 状态与预期不一致。\n")
    if args.example:
        print("教学示例通过。")


if __name__ == "__main__":
    main()
