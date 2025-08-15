import sys
from pathlib import Path

# Add the product recommendation folder to PATH
backend_root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_root_dir))

from information.core.product_information_functions import identify_product_id, reply_from_no_product_id, check_id_format, reply_from_invalid_product_id, get_product_info, reply_from_product_id_not_found, answer_user_query


def reply_to_last_message(history):
    skip = False
    extracted_product_ids = identify_product_id(history.copy())
    if len(extracted_product_ids) == 0:
        print("[[NO PRODUCT ID]]")
        answer = reply_from_no_product_id(history)
        skip = True
    for extracted_product_id in extracted_product_ids:
        if not skip:
            id_is_valid = check_id_format(extracted_product_id)
            if not id_is_valid:
                print("[[INVALID PRODUCT ID]]")
                answer = reply_from_invalid_product_id(history)
                skip = True
        if not skip:
            product_info = get_product_info(extracted_product_id)
            if len(product_info) == 0:
                print("[[PRODUCT ID NOT FOUND]]")
                answer = reply_from_product_id_not_found(history)
                skip = True
    if not skip:
        answer = answer_user_query(history, product_info)

    return "".join(answer)

print("How can I help you?")

history = [None]
while True:

    user_msg = input("\n\n>>> ")
    history.append({"role": "user", "content": user_msg})

    reply = reply_to_last_message(history)
    history.append({"role": "assistant", "content": reply})

    print(f"\n\n>>> {reply}")
