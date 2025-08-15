import json

from django.http import JsonResponse, StreamingHttpResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt
from django.middleware.csrf import CsrfViewMiddleware

from .core.router import is_information_request
from .core.frontend_interface import extract_and_match_attributes_from_request, find_product_matches, generate_reply_email, match_user_attribute_request, translate_message
from .core.attribute_matching_filter import filter_step, unit_step_filter

from shared.openai_utils import load_prompt
from shared.google_sheet_utils import write_google_sheet
from shared.concurrent_utils import executor


def fetch_prompts_area(request):
    type = load_prompt("recommendation", "product_type")
    range = load_prompt("recommendation", "product_range")
    colors = load_prompt("recommendation", "available_colors")
    certification = load_prompt("recommendation", "certification")
    features = load_prompt("recommendation", "features")
    industry = load_prompt("recommendation", "industry_name")
    customer_segment = load_prompt("recommendation", "customer_segment")
    materials = load_prompt("recommendation", "materials")
    quality_number = load_prompt("recommendation", "quality_number")

    return JsonResponse({"type": type,
                         "range": range,
                         "colors": colors,
                         "certification": certification,
                         "features": features,
                         "industry": industry,
                         "customer_segment": customer_segment, 
                         "materials": materials,
                         "quality_number": quality_number,
                        })


def add_to_sheet(request):
    """Appends rows to a given Google Sheet range using a service account."""
    try:
        data = request.POST
        spreadsheet_id = data.get('sheetID')
        range_name = data.get('range')
        values = eval(data.get('values'))
        values = [[str(x) for x in y] for y in values]
        for i in range(len(values)):
            for j in range(len(values[i])):
                values[i][j] = values[i][j][:50000]
        body = {
            'values': values
        }
        write_google_sheet(spreadsheet_id, range_name, body)
        return JsonResponse(data={}, status=200)
    except Exception as e:
        print(f"Error in add_to_sheet: {e}")
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def filter_all_matches_with_context(request):
    try:
        data = request.POST
        exact_matches = json.loads(data.get('exact_matches'))
        semantic_matches = json.loads(data.get('semantic_matches'))
        message = data.get('message')
        prompt = data.get('prompt')
        structure = data.get('structure')

        exact_matches_kept = filter_step(exact_matches, message, prompt, structure)
        semantic_matches_kept = filter_step(semantic_matches, message, prompt, structure)

        exact_matches_filtered = {}
        semantic_matches_filtered = {}

        for key, items in exact_matches.items():
            exact_matches_filtered[key] = []
            kept_values = {item['value']
                           for item in exact_matches_kept.get(key, [])}
            for item in items:
                item_copy = item.copy()
                item_copy["checked"] = item['value'] in kept_values
                exact_matches_filtered[key].append(item_copy)

        for key, items in semantic_matches.items():
            semantic_matches_filtered[key] = []
            kept_values = {item['value']
                           for item in semantic_matches_kept.get(key, [])}
            for item in items:
                item_copy = item.copy()
                item_copy["checked"] = item['value'] in kept_values
                semantic_matches_filtered[key].append(item_copy)
        return JsonResponse({"exact": exact_matches_filtered, "semantic": semantic_matches_filtered})
    except Exception as e:
        print("An Error occured in RAG-filter step:", e)
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)

def filter_one_matches_with_context(request):
    try:
        data = request.POST
        attribute_name = data.get('attribute_name')
        exact_matches = json.loads(data.get('exact_matches'))
        semantic_matches = json.loads(data.get('semantic_matches'))
        message = data.get('message')
        prompt = data.get("prompt")
        structure = data.get("structure")

        exact_matches_kept = unit_step_filter(attribute_name, exact_matches, message, prompt, structure)
        semantic_matches_kept = unit_step_filter(attribute_name, semantic_matches, message, prompt, structure)

        exact_matches_filtered = []
        semantic_matches_filtered = []

        for item in exact_matches:
            kept_values = [elt["value"] for elt in exact_matches_kept]
            item_copy = item.copy()
            item_copy["checked"] = item['value'] in kept_values
            exact_matches_filtered.append(item_copy)

        for item in semantic_matches:
            kept_values = [elt["value"] for elt in semantic_matches_kept]
            item_copy = item.copy()
            item_copy["checked"] = item['value'] in kept_values
            semantic_matches_filtered.append(item_copy)
        return JsonResponse({"exact": exact_matches_filtered, "semantic": semantic_matches_filtered})
    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def extract_attributes_from_email(request):
    try:
        data = request.POST
        prompts = json.loads(data.get('prompts'))
        message = data.get('message')
        structures = json.loads(data.get('structures'))
        n = data.get('max')
        
        if n == "inf":
            n = None
        else:
            n = int(n)
        for prompt in prompts:
            if len(prompts[prompt]) == 0:
                prompts[prompt] = None
                        
        for structure in structures:
            if len(structures[structure]) == 0:
                structures[structure] = None

        attributes = [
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
        
        attribute_variables = [
            "product_type",
            "available_colors",
            "features",
            "certification",
            "industry_name",
            "product_range",
            "customer_segment",
            "materials",
            "quality_number",
        ]

        exact_matches = {}
        semantic_matches = {}
        keywords = {}

        inputs = []
        for k in range(len(attributes)):
            inputs.append((message, attribute_variables[k], n, prompts[attributes[k]], structures[attributes[k]]))

        futures = [executor.submit(extract_and_match_attributes_from_request, *args)
                   for args in inputs]
        results = [future.result() for future in futures]
        for k in range(len(attributes)):
            exact_match, semantic_match, keyword = results[k]
            exact_matches[attributes[k]] = exact_match
            semantic_matches[attributes[k]] = semantic_match
            keywords[attributes[k]] = keyword
        return JsonResponse({"exact": exact_matches, "semantic": semantic_matches, "keywords": keywords})
    except Exception as e:
        print(f"Error in extract_attributes_from_email: {e}")
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def find_products(request):
    try:
        data = request.POST
        exact_attributes = json.loads(data.get('exact_attributes'))
        semantic_attributes = json.loads(data.get('semantic_attributes'))
        keywords = json.loads(data.get('keywords'))
        n = data.get('max')
        if n == "inf":
            n = None
        else:
            n = int(n)
        response = find_product_matches(
            exact_attributes, semantic_attributes, keywords, n)
        return JsonResponse({"products": response})
    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


@csrf_exempt
def generate_email(request):
    reason = CsrfViewMiddleware(
        lambda _: None).process_view(request, None, (), {})
    if reason:
        return HttpResponseForbidden('CSRF validation failed: ' + str(reason), status=403)
    try:
        data = request.POST
        products = json.loads(data['products'])
        email = data['email']
        email_prompt = data['prompt']
        return StreamingHttpResponse(generate_reply_email(
            email, products, email_prompt), content_type="text/plain")
    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def generate_attributes(request):
    try:
        data = request.POST
        attribute_name = data.get('attribute_name')
        input = data.get('input')
        max = data.get('max')
        if max == "inf":
            max = None
        else:
            max = int(max)
        new_exact_attributes, new_semantic_attributes = match_user_attribute_request(
            input, attribute_name, max)
        return JsonResponse({"exact_attributes": new_exact_attributes, "semantic_attributes": new_semantic_attributes})
    except Exception as e:
        print(f"Error in generate_attributes: {e}")
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def translate(request):
    try:
        data = request.POST
        message = data.get('message')
        prompt = data.get('prompt')
        translation = translate_message(message, prompt)
        return JsonResponse({"translation": translation})
    except Exception as e:
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)


def identify_id_based_query(request):
    try:
        data = request.POST
        message = data['message']
        history = [{}, {"role": "user", "content": message}]
        prompt = data['prompt']
        structures = json.loads(data['structures'])
        type, rerouting_message = is_information_request(
            history, prompt, structures)
        return JsonResponse({"request_type": type, "rerouting_message": rerouting_message})
    except Exception as e:
        print("Error occured in identify_id_based_query", e)
        return JsonResponse({"answer": "Something bad happened", "error": str(e)}, status=500)
