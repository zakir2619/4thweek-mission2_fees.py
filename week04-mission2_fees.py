import csv
import json
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "fees.json"
BACKUP_FILE = DATA_DIR / "fees_backup.json"
LOG_FILE = DATA_DIR / "payments.log"
CSV_FILE = DATA_DIR / "fee_report.csv"


def load_data():
    DATA_DIR.mkdir(exist_ok=True)
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print("ফাইল নষ্ট, নতুন খাতা শুরু হচ্ছে")
        DATA_FILE.replace(BACKUP_FILE)  # বোনাস: নষ্ট ফাইল রেখে দেওয়া
        return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def read_amount(message):
    text = input(message)
    try:
        amount = int(text)
    except ValueError:
        raise ValueError("শুধু সংখ্যা লিখুন")
    if amount <= 0:
        raise ValueError("টাকার পরিমাণ ০-এর বেশি হতে হবে")
    return amount


def add_student(data):
    name = input("নাম: ").strip()
    if not name:
        raise ValueError("নাম খালি রাখা যাবে না")
    if name in data:
        raise ValueError("এই নামে ছাত্র আগেই আছে")
    fee = read_amount("মাসিক ফি: ")
    data[name] = {"fee": fee, "paid": 0}
    save_data(data)
    print("ছাত্র যোগ হয়েছে")


def pay_fee(data):
    name = input("নাম: ").strip()
    student = data[name] 
    amount = read_amount("কত টাকা: ")
    if amount > student["fee"] - student["paid"]:
        raise ValueError("বাকির চেয়ে বেশি টাকা নেওয়া যাবে না")
    student["paid"] += amount
    save_data(data)
    time = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{time} | {name} | {amount}\n")
    print("ফি জমা হয়েছে")


def show_report(data):
    total_paid = 0
    total_due = 0
    for name, info in data.items():
        due = info["fee"] - info["paid"]
        total_paid += info["paid"]
        total_due += due
        print(f"{name}: বাকি ৳{due}")
    print(f"মোট জমা ৳{total_paid} | মোট বাকি ৳{total_due}")


def make_csv(data):
    with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["নাম", "মাসিক ফি", "জমা", "বাকি"])
        for name, info in data.items():
            writer.writerow([name, info["fee"], info["paid"], info["fee"] - info["paid"]])
    print("CSV রিপোর্ট তৈরি হয়েছে")


def main():
    data = load_data()
    while True:
        print("\n১. ছাত্র যোগ  ২. ফি জমা  ৩. রিপোর্ট  ৪. CSV  ০. বের হওয়া")
        choice = input("আপনার পছন্দ: ").strip()
        try:
            if choice in ("1", "১"):
                add_student(data)
            elif choice in ("2", "২"):
                pay_fee(data)
            elif choice in ("3", "৩"):
                show_report(data)
            elif choice in ("4", "৪"):
                make_csv(data)
            elif choice in ("0", "০"):
                break
            else:
                print("সঠিক নম্বর দিন")
        except KeyError:
            print("এই নামে কোনো ছাত্র নেই")
        except ValueError as error:
            print(error)


if __name__ == "__main__":
    main()