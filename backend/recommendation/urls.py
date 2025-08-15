from django.urls import path
from .views import extract_attributes_from_email, find_products, generate_email, generate_attributes, translate, add_to_sheet, identify_id_based_query, fetch_prompts_area, filter_all_matches_with_context, filter_one_matches_with_context

urlpatterns = [
    path('identify_id_based_query', identify_id_based_query),
    path('extract_attributes_from_email', extract_attributes_from_email),
    path('find_products', find_products),
    path('generate_email', generate_email),
    path('generate_attributes', generate_attributes),
    path('translate', translate),
    path('sheet', add_to_sheet),
    path('fetch_prompts_area', fetch_prompts_area),
    path('filter_all_with_context', filter_all_matches_with_context),
    path('filter_one_with_context', filter_one_matches_with_context),
]
