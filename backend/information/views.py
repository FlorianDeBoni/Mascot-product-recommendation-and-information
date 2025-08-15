from django.http import HttpResponseForbidden, JsonResponse, StreamingHttpResponse
from django.middleware.csrf import CsrfViewMiddleware
from django.views.decorators.csrf import csrf_exempt
from .core.frontend_interface import is_product_recommendation_request, ID_extraction, is_valid_ID, get_product_informations, generate_reply
from shared.openai_utils import send_chat_completion_stream, load_prompt, send_chat_completion_search_stream
from shared.google_sheet_utils import read_google_sheet, write_google_sheet
from recommendation.core.frontend_interface import translate_message, extract_and_match_attributes_from_request, find_product_matches
from recommendation.core.attribute_matching_filter import filter_step
from shared.concurrent_utils import executor

def add_to_sheet(request):
    """Appends rows to a given Google Sheet range using a service account."""
    try:
        data = request.POST
        spreadsheet_id = data.get('sheetID')
        range_name = data.get('range')
        values = eval(data.get('values'))
        values = [[str(x) for x in y] for y in values]
        body = {
            'values': values
        }
        write_google_sheet(spreadsheet_id, range_name, body)
        return JsonResponse(data={}, status=200)
    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def getHistory(request):
    try:
        data = request.POST
        spreadsheet_id = data.get('sheetID')
        range_name = data.get('range')
        session = data.get('sessionID')
        thread = data.get('threadID')
        logs = read_google_sheet(spreadsheet_id, range_name)
        res = []
        for row in logs:
            if row[2] == session and row[3] == thread:
                res.append({"role": "user", "content": row[4]})
                res.append({"role": "assistant", "content": row[5]})
        return JsonResponse({"history": res})
    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def extractIDS(request):
    try:
        data = request.POST
        history = eval(data["history"])
        base_prompt = data["prompt"]
        if base_prompt == "":
            base_prompt = None
        structure = data["structure"]
        if structure == "":
            structure = None    
        res = ID_extraction(history, base_prompt, structure)
        return JsonResponse({"IDS": res})

    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def identifyRecommendation(request):
    try:
        data = request.POST
        message = data["message"]
        base_prompt = data["prompt"]
        if base_prompt == "":
            base_prompt = None
        structures = eval(data["structures"])
        for structure in structures:
            if structure["value"] == "":
                structure["value"] = None
        payload = [
            {
                "role": "system",
                "content": "",
            },
            {
                "role": "user",
                "content": message,
            }
        ]
        request_type, gpt_message = is_product_recommendation_request(
            payload, base_prompt, structures)
        return JsonResponse({"request_type": request_type, "message": gpt_message})

    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def checkIDFormat(request):
    try:
        data = request.POST
        ID = data["ID"]
        res = is_valid_ID(ID)
        return JsonResponse({"is_valid_ID": res})

    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def getProductFromID(request):
    try:
        data = request.POST
        ID = data["ID"]
        res = get_product_informations(ID)
        if len(res) == 0:
            res = None
        return JsonResponse({"info": res})

    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


@csrf_exempt
def answer_question(request):
    reason = CsrfViewMiddleware(
        lambda _: None).process_view(request, None, (), {})
    if reason:
        return HttpResponseForbidden('CSRF validation failed: ' + str(reason), status=403)
    try:
        data = request.POST
        history = eval(data["history"])
        products_info = eval(data["products_info"])
        base_prompt = data["prompt"]
        if base_prompt == "":
            base_prompt = None
        return StreamingHttpResponse(generate_reply(history, products_info, base_prompt), content_type="text/plain")

    except Exception as e:
        print(e)
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


@csrf_exempt
def answer_recommendation_request(request):
    reason = CsrfViewMiddleware(
        lambda _: None).process_view(request, None, (), {})
    if reason:
        return HttpResponseForbidden('CSRF validation failed: ' + str(reason), status=403)

    def answer_recommendation(message):

        def full_extraction(message):

            # Translate the message to English
            translation = translate_message(message, '')

            # Extract attributes from the translated message
            n = 5
            prompts = {'Product type': None,
                       'Available colors': None,
                       'Features': None,
                       'Certification': None,
                       'Industry name': None,
                       'Product range': None,
                       'Customer segment': None,
                       'Materials': None,
                       'Quality number': None}

            format_dict = [
                "Product type",
                "Available colors",
                "Features",
                "Certification",
                "Industry name",
                "Product range",
                "Customer segment",
                "Materials",
                "Quality number",
            ]
            convert_keys = {"Product type": "product_type",
                            "Available colors": "available_colors",
                            "Features": "features",
                            "Certification": "certification",
                            "Industry name": "industry_name",
                            "Product range": "product_range",
                            "Customer segment": "customer_segment", 
                            "Materials": "materials",
                            "Quality number": "quality_number",
                            }

            exact_matches = {}
            semantic_matches = {}
            keywords = {}

            inputs = [
                (translation, value, n, prompts[key], None)
                for key, value in convert_keys.items()
            ]

            futures = [executor.submit(extract_and_match_attributes_from_request, *args)
                       for args in inputs]
            results = [future.result() for future in futures]
            for k in range(len(format_dict)):
                exact_match, semantic_match, keyword = results[k]
                exact_matches[format_dict[k]] = exact_match
                semantic_matches[format_dict[k]] = semantic_match
                keywords[format_dict[k]] = keyword

            # Generating product recommendations
            keywords = {convert_keys[key]: value for key, value in keywords.items()}
            exact_attributes = {
                convert_keys[key]: value for key, value in exact_matches.items()}
            semantic_attributes = {
                convert_keys[key]: value for key, value in semantic_matches.items()}

            # Rag like filtering
            exact_matches_filtered = filter_step(exact_attributes, translation, "", "")
            semantic_matches_filtered = filter_step(semantic_attributes, translation, "", "")
            
            products = find_product_matches(
                exact_matches_filtered, semantic_matches_filtered, keywords, 5)
            return products

        recommendations = full_extraction(
            message)

        USER_PROMPT = f"""Here is the user query:
{message}

Here are the recommendations found:
{recommendations}"""
        RECOMMANDED_PRODUCTS_BASE_PROMPT = load_prompt(
            "information", "recommended_products_base")
        history = [{'role': 'system', 'content': RECOMMANDED_PRODUCTS_BASE_PROMPT},
                   {'role': 'user', 'content': USER_PROMPT}]
        yield from send_chat_completion_stream(history)

    try:
        data = request.POST
        message = data["message"]
        return StreamingHttpResponse(answer_recommendation(message), content_type="text/plain")

    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def generic_answer_misuse(request):
    try:
        # Question + prompt
        data = request.POST
        question = data["question"]
        base_prompt = data["prompt"]
        if base_prompt == "":
            MISUSE_ANSWER_PROMPT = load_prompt("information", "misuse_answer")
        else:
            MISUSE_ANSWER_PROMPT = base_prompt
        history = [{'role': 'system', 'content': MISUSE_ANSWER_PROMPT},
                   {'role': 'user', 'content': question}]
        return StreamingHttpResponse(send_chat_completion_stream(history), content_type="text/plain")
    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


@csrf_exempt
def answer_web(request):
    reason = CsrfViewMiddleware(
        lambda _: None).process_view(request, None, (), {})
    if reason:
        return HttpResponseForbidden('CSRF validation failed: ' + str(reason), status=403)

    try:
        data = request.POST
        history = eval(data["history"])
        products_info = eval(data["products_info"])
        sources = ""
        for product_info in products_info:
            url = list(product_info.values())[0]["Product URL"]
            sources += f"- {url}\n"
        history.append(
            {"role": "system", "content": f"Provide more details in your answer using the following sources:\n{sources}\n\nOnly answer regarding the selected products asked by the user.\nIf you haven't found the information within the previous sources, use Mascot's official website and retailers.\n**Keep your answer brief**."})
        return StreamingHttpResponse(send_chat_completion_search_stream(history), content_type="text/plain")

    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


@csrf_exempt
def answer_web_generic(request):
    reason = CsrfViewMiddleware(
        lambda _: None).process_view(request, None, (), {})
    if reason:
        return HttpResponseForbidden('CSRF validation failed: ' + str(reason), status=403)

    try:
        data = request.POST
        history = eval(data["history"])
        history.append(
            {"role": "system", "content": f"Provide more details in your answer using Mascot's official website and retailers and eventually other sources if really needed.\n**Keep your answer brief**."})
        return StreamingHttpResponse(send_chat_completion_search_stream(history), content_type="text/plain")

    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)
