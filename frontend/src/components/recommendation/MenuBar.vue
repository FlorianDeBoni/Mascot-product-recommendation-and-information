<!-- The side menu component -->

<template>
  <div>
    <!-- Toggle button -->
    <div style="position: fixed; top: 1%; left: 0.5%; z-index: 10001;">
      <BurgerButton ref="burger_button" @move_bar="toggle_menu"></BurgerButton>
    </div>
    <div id="menu" style="height:100%;" :class="{ open: is_menu_open, close: !is_menu_open }">
      <div :class="{ open: is_menu_open, close: !is_menu_open }"
        style="position: fixed; top: 0.5px; left: 0; width: 32vw; height: 8%; background-color: white; z-index: 10000; text-align: center; margin-left: -20px; transition: left 0.5s ease-in-out;">
      </div>
      <div style="height: 8%;">
      </div>
      <div style="text-align: center;">
        <h1>
          Details of the intermediate results
        </h1>
      </div>

      <div style="margin-bottom: 5vh;">
        <!-- Slider area -->
        <SliderVue ref="max_products" :min="1" :max="50" label="Maximum number of products to show"></SliderVue>
      </div>

      <!-- Extracted keywords area -->
      <details>
        <summary style="text-align: center; font-size: 1.5em; cursor: pointer;">
          <HelpButton style="z-index: 1000; position: absolute; scale: 0.9; top: 10%; left: 1%;" position_text="250%" 
            position_arrow="14.25%"
            text="This section shows the relevant keywords that have been extracted from the input query. In this section you can see which keywords have been found for every single attribute type. Note that the results rely on the prompts defined in the 'Prompts for extraction' area.">
          </HelpButton>
          <div>
            Extracted keywords <span>({{
              (this.$refs["Keywords Product type"]?.items.length || 0)
              + (this.$refs["Keywords Product range"]?.items.length || 0)
              + (this.$refs["Keywords Available colors"]?.items.length || 0)
              + (this.$refs["Keywords Certification"]?.items.length || 0)
              + (this.$refs["Keywords Features"]?.items.length || 0)
              + (this.$refs["Keywords Industry name"]?.items.length || 0)
              + (this.$refs["Keywords Customer segment"]?.items.length || 0)
              + (this.$refs["Keywords Materials"]?.items.length || 0)
              + (this.$refs["Keywords Quality number"]?.items.length || 0)
            }})</span>
          </div>
        </summary>
        <div>
          <KeywordsVue ref="Keywords Product type" title="Product type"></KeywordsVue>
          <KeywordsVue ref="Keywords Product range" title="Product range"></KeywordsVue>
          <KeywordsVue ref="Keywords Available colors" title="Available colors"></KeywordsVue>
          <KeywordsVue ref="Keywords Certification" title="Certification"></KeywordsVue>
          <KeywordsVue ref="Keywords Features" title="Features"></KeywordsVue>
          <KeywordsVue ref="Keywords Industry name" title="Industry name"></KeywordsVue>
          <KeywordsVue ref="Keywords Customer segment" title="Customer segment"></KeywordsVue>
          <KeywordsVue ref="Keywords Materials" title="Materials"></KeywordsVue>
          <KeywordsVue ref="Keywords Quality number" title="Quality number"></KeywordsVue>
        </div>
      </details>
      <div style="height: 3vh;"></div>
      <!-- Extracted attributes area -->
      <details>
        <summary style="text-align: center; font-size: 1.5em; cursor: pointer;">
          <HelpButton style="z-index: 999; position: absolute; scale: 0.9; top: 10%; left: 1%;" position_text="250%"
            position_arrow="14.25%"
            text="This section displays the closest attributes from the database which match the extracted keywords. They are sorted into attributes categories. You can add new ones based on description with the 'Search new attributes' button.">
          </HelpButton>
          <div>
            Attributes <span>({{
              ((this.$refs["product_type"]?.attribute_checked ? ([...this.$refs["product_type"]?.exact_items,
              ...this.$refs["product_type"]?.semantic_items].filter(obj => obj.checked).length || 0) : 0) || 0)
              + ((this.$refs["product_range"]?.attribute_checked ? ([...this.$refs["product_range"]?.exact_items,
              ...this.$refs["product_range"]?.semantic_items].filter(obj => obj.checked).length || 0) : 0) || 0)
              + ((this.$refs["available_colors"]?.attribute_checked ? ([...this.$refs["available_colors"]?.exact_items,
              ...this.$refs["available_colors"]?.semantic_items].filter(obj => obj.checked).length || 0) : 0) || 0)
              + ((this.$refs["certification"]?.attribute_checked ? ([...this.$refs["certification"]?.exact_items,
              ...this.$refs["certification"]?.semantic_items].filter(obj => obj.checked).length || 0) : 0) || 0)
              + ((this.$refs["features"]?.attribute_checked ? ([...this.$refs["features"]?.exact_items,
              ...this.$refs["features"]?.semantic_items].filter(obj => obj.checked).length || 0) : 0) || 0)
              + ((this.$refs["industry_name"]?.attribute_checked ? ([...this.$refs["industry_name"]?.exact_items,
              ...this.$refs["industry_name"]?.semantic_items].filter(obj => obj.checked).length || 0) : 0) || 0)
              + ((this.$refs["customer_segment"]?.attribute_checked ? ([...this.$refs["customer_segment"]?.exact_items,
              ...this.$refs["customer_segment"]?.semantic_items].filter(obj => obj.checked).length || 0) : 0) || 0)
              + ((this.$refs["materials"]?.attribute_checked ? ([...this.$refs["materials"]?.exact_items,
              ...this.$refs["materials"]?.semantic_items].filter(obj => obj.checked).length || 0) : 0) || 0)
              + ((this.$refs["quality_number"]?.attribute_checked ? ([...this.$refs["quality_number"]?.exact_items,
              ...this.$refs["quality_number"]?.semantic_items].filter(obj => obj.checked).length || 0) : 0) || 0)
            }})</span>
          </div>
        </summary>
        <div>
          <ListCheckbox ref="product_type" @loading="loading" title="Product type" :parentLoading="is_loading"></ListCheckbox>
          <ListCheckbox ref="product_range" @loading="loading" title="Product range" :parentLoading="is_loading"></ListCheckbox>
          <ListCheckbox ref="available_colors" @loading="loading" title="Available colors" :parentLoading="is_loading"></ListCheckbox>
          <ListCheckbox ref="certification" @loading="loading" title="Certification" :parentLoading="is_loading"></ListCheckbox>
          <ListCheckbox ref="features" @loading="loading" title="Features" :parentLoading="is_loading"></ListCheckbox>
          <ListCheckbox ref="industry_name" @loading="loading" title="Industry name" :parentLoading="is_loading"></ListCheckbox>
          <ListCheckbox ref="customer_segment" @loading="loading" title="Customer segment" :parentLoading="is_loading"></ListCheckbox>
          <ListCheckbox ref="materials" @loading="loading" title="Materials" :parentLoading="is_loading"></ListCheckbox>
          <ListCheckbox ref="quality_number" @loading="loading" title="Quality number" :parentLoading="is_loading"></ListCheckbox>
        </div>
      </details>
      <div style="height: 3vh;"></div>
      <!-- Matched products area -->
      <details>
        <summary style="text-align: center; font-size: 1.5em; cursor: pointer;">
          <HelpButton style="z-index: 998; position: absolute; scale: 0.9; top: 10%; left: 1%;" position_text="250%"
            position_arrow="14.25%"
            text="In this section, you will find products matching the selected attributes and can generate new by clicking on the 'Find new products with those attributes' button (the new products found overwrite the previous ones). You can select products to include in your email you generate by clicking on the 'Generate a new email from this selection' button.">
          </HelpButton>
          <div>
            Products
          </div>
        </summary>
        <div>
          <div style="width: 100%; text-align: center;">
            <div style="height: 3vh;"></div>
            <PrettyButton @click="generate_products(false)" button_text="Find new products with those attributes">
            </PrettyButton>
          </div>
          <div style="margin-top: 1.2em;margin-bottom: 1.2em;">
            <ProductVue ref="product"></ProductVue>
          </div>
        </div>
      </details>
      <div style="height: 3vh;"></div>
      <div style="width: 100%; text-align: center; margin-bottom: 50px;">
        <PrettyButton @click="this.$emit('new_email')" color="#4B0082" active-color="#360062" focus-color="#250041"
          hover-color="rgba(75, 0, 130, 0.5)" button_text="Generate a new email from this selection"></PrettyButton>
      </div>
    </div>
  </div>
</template>

<script>
import ListCheckbox from './ListCheckbox.vue';
import ProductVue from './ProductVue.vue';
import BurgerButton from '../shared/BurgerButton.vue';
import PrettyButton from './PrettyButton.vue';
import KeywordsVue from './KeywordsVue.vue';
import axios from 'axios';
import HelpButton from '../shared/HelpButton.vue';
import SliderVue from './SliderVue.vue';

export default {
  emits: ["toggle_menu", "new_email", "message", "loading"],
  components: {
    ListCheckbox,
    ProductVue,
    BurgerButton,
    PrettyButton,
    KeywordsVue,
    HelpButton,
    SliderVue,
  },
  data() {
    return {
      is_menu_open: false,
      is_loading: false
    };
  },
  methods: {
    loading(state) {
      // To control if the app is loading 
      this.is_loading = state;
      this.$emit("loading", this.is_loading);
      if (state) {
        this.$emit("message", "Looking for new attributes");
      }
    },
    toggle_menu(checked) {
      // Open/close the menu
      this.is_menu_open = checked;
      this.$emit("toggle_menu", checked);
    },
    async update_step1(exact_attributes, semantic_attributes) {
      // Once the keywords are extracted, the homeVue will launch this method to update the menu with the extracted keywords and the matched attributes
      if (!this.is_loading) {
        // Updating areas
        this.is_loading = true;
        this.$emit("loading", this.is_loading);

        let formData = new URLSearchParams();
        formData.append("exact_matches", JSON.stringify(exact_attributes));
        formData.append("semantic_matches", JSON.stringify(semantic_attributes));
        formData.append("message", this.$parent.email_input);
        let prompt = this.$parent.$refs.context_filter.prompt;
        if (prompt.trim() == '') prompt = '';
        formData.append("prompt", prompt);
        let structure = this.$parent.$refs.context_filter.$refs.structure.fields[0].value;
        if (structure.trim() == '') structure = '';
        formData.append("structure", structure);
        let response = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/filter_all_with_context`, formData, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});

        const exact_attributes_filtered = response.data.exact;
        const semantic_attributes_filtered = response.data.semantic;

        const product_type_exact = exact_attributes_filtered["Product type"] || [];
        const available_colors_exact = exact_attributes_filtered["Available colors"] || [];
        const features_exact = exact_attributes_filtered["Features"] || [];
        const certification_exact = exact_attributes_filtered["Certification"] || [];
        const product_range_exact = exact_attributes_filtered["Product range"] || [];
        const industry_name_exact = exact_attributes_filtered["Industry name"] || [];
        const customer_segment_exact = exact_attributes_filtered["Customer segment"] || [];
        const materials_exact = exact_attributes_filtered["Materials"] || [];
        const quality_number_exact = exact_attributes_filtered["Quality number"] || [];

        this.$refs.product_type.exact_items = product_type_exact;
        this.$refs.available_colors.exact_items = available_colors_exact;
        this.$refs.features.exact_items = features_exact;
        this.$refs.certification.exact_items = certification_exact;
        this.$refs.product_range.exact_items = product_range_exact;
        this.$refs.industry_name.exact_items = industry_name_exact;
        this.$refs.customer_segment.exact_items = customer_segment_exact;
        this.$refs.materials.exact_items = materials_exact;
        this.$refs.quality_number.exact_items = quality_number_exact;

        const product_type_semantic = semantic_attributes_filtered["Product type"] || [];
        const available_colors_semantic = semantic_attributes_filtered["Available colors"] || [];
        const features_semantic = semantic_attributes_filtered["Features"] || [];
        const certification_semantic = semantic_attributes_filtered["Certification"] || [];
        const product_range_semantic = semantic_attributes_filtered["Product range"] || [];
        const industry_name_semantic = semantic_attributes_filtered["Industry name"] || [];
        const customer_segment_semantic = semantic_attributes_filtered["Customer segment"] || [];
        const materials_semantic = semantic_attributes_filtered["Materials"] || [];
        const quality_number_semantic = semantic_attributes_filtered["Quality number"] || [];
        
        this.$refs.product_type.semantic_items = product_type_semantic;
        this.$refs.available_colors.semantic_items = available_colors_semantic;
        this.$refs.features.semantic_items = features_semantic;
        this.$refs.certification.semantic_items = certification_semantic;
        this.$refs.product_range.semantic_items = product_range_semantic;
        this.$refs.industry_name.semantic_items = industry_name_semantic;
        this.$refs.customer_segment.semantic_items = customer_segment_semantic;
        this.$refs.materials.semantic_items = materials_semantic;
        this.$refs.quality_number.semantic_items = quality_number_semantic;

        // Generate the products
        await this.generate_products(true);
        this.is_loading = false;
        this.$emit("loading", this.is_loading);
      }
    },
    async generate_products(force) {
      // To generate products from the matched attributes selected
      if (force || !this.is_loading) {
        this.$refs.product.products = [];
        this.$emit("message", "Finding matching products");
        this.is_loading = true;
        this.$emit("loading", this.is_loading);
        let exact_attributes = {
          product_type: (this.$refs.product_type?.attribute_checked) ? this.$refs.product_type.exact_items.filter(item => item.checked) : [],
          available_colors: (this.$refs.available_colors?.attribute_checked) ? this.$refs.available_colors.exact_items.filter(item => item.checked) : [],
          features: (this.$refs.features?.attribute_checked) ? this.$refs.features.exact_items.filter(item => item.checked) : [],
          certification: (this.$refs.certification?.attribute_checked) ? this.$refs.certification.exact_items.filter(item => item.checked) : [],
          product_range: (this.$refs.product_range?.attribute_checked) ? this.$refs.product_range.exact_items.filter(item => item.checked) : [],
          industry_name: (this.$refs.industry_name?.attribute_checked) ? this.$refs.industry_name.exact_items.filter(item => item.checked) : [],
          customer_segment: (this.$refs.customer_segment?.attribute_checked) ? this.$refs.customer_segment.exact_items.filter(item => item.checked) : [],
          materials: (this.$refs.materials?.attribute_checked) ? this.$refs.materials.exact_items.filter(item => item.checked) : [],
          quality_number: (this.$refs.quality_number?.attribute_checked) ? this.$refs.quality_number.exact_items.filter(item => item.checked) : [],
        };
        let semantic_attributes = {
          product_type: (this.$refs.product_type?.attribute_checked) ? this.$refs.product_type.semantic_items.filter(item => item.checked) : [],
          available_colors: (this.$refs.available_colors?.attribute_checked) ? this.$refs.available_colors.semantic_items.filter(item => item.checked) : [],
          features: (this.$refs.features?.attribute_checked) ? this.$refs.features.semantic_items.filter(item => item.checked) : [],
          certification: (this.$refs.certification?.attribute_checked) ? this.$refs.certification.semantic_items.filter(item => item.checked) : [],
          product_range: (this.$refs.product_range?.attribute_checked) ? this.$refs.product_range.semantic_items.filter(item => item.checked) : [],
          industry_name: (this.$refs.industry_name?.attribute_checked) ? this.$refs.industry_name.semantic_items.filter(item => item.checked) : [],
          customer_segment: (this.$refs.customer_segment?.attribute_checked) ? this.$refs.customer_segment.semantic_items.filter(item => item.checked) : [],
          materials: (this.$refs.materials?.attribute_checked) ? this.$refs.materials.semantic_items.filter(item => item.checked) : [],
          quality_number: (this.$refs.quality_number?.attribute_checked) ? this.$refs.quality_number.semantic_items.filter(item => item.checked) : [],
        }

        const keywords = {
          product_type: this.$refs["Keywords Product type"].items,
          available_colors: this.$refs["Keywords Available colors"].items,
          features: this.$refs["Keywords Features"].items,
          certification: this.$refs["Keywords Certification"].items,
          product_range: this.$refs["Keywords Product range"].items,
          industry_name: this.$refs["Keywords Industry name"].items,
          customer_segment: this.$refs["Keywords Customer segment"].items,
          materials: this.$refs["Keywords Materials"].items,
          quality_number: this.$refs["Keywords Quality number"].items,
        };
        // Make the request to the backend
        const formData = new URLSearchParams();
        formData.append("exact_attributes", JSON.stringify(exact_attributes));
        formData.append("semantic_attributes", JSON.stringify(semantic_attributes));
        formData.append("keywords", JSON.stringify(keywords));
        const max_products = this.$refs.max_products.slider_value;
        const n = (max_products < this.$refs.max_products.max)? max_products : "inf";
        formData.append("max", n);
        const response = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/find_products`, formData, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
        // Update the logs sheet
        if (!force) {
          const now = new Date();
          const readable_date_time = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()} ` +
            `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}`;
          const values = [
              [now.getTime(),
              readable_date_time,
              [...exact_attributes.product_type, ...semantic_attributes.product_type].map(item => { return item.value }),
              [...exact_attributes.available_colors, ...semantic_attributes.available_colors].map(item => { return item.value }),
              [...exact_attributes.features, ...semantic_attributes.features].map(item => { return item.value }),
              [...exact_attributes.certification, ...semantic_attributes.certification].map(item => { return item.value }),
              [...exact_attributes.product_range, ...semantic_attributes.product_range].map(item => { return item.value }),
              [...exact_attributes.industry_name, ...semantic_attributes.industry_name].map(item => { return item.value }),
              [...exact_attributes.customer_segment, ...semantic_attributes.customer_segment].map(item => { return item.value }),
              [...exact_attributes.materials, ...semantic_attributes.materials].map(item => { return item.value }),
              [...exact_attributes.quality_number, ...semantic_attributes.quality_number].map(item => { return item.value }),
              response.data.products
              ]
            ];
          const form_data = new URLSearchParams();
          form_data.append("sheetID", process.env.VUE_APP_SHEET_ID);
          form_data.append("range", "Products Request");
          form_data.append("values", JSON.stringify(values));
          axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/sheet`, form_data, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
        }
        const new_products = response.data.products.map(obj => ({ ...obj, checked: true }));
        const existing_Ids = new Set(this.$refs.product.products.map(product => product.id));
        const unique_products = new_products.filter(product => !existing_Ids.has(product.id));
        this.$refs.product.products.push(...unique_products);
        this.is_loading = false;
        this.$emit("loading", this.is_loading);
      }
    },
  },
};
</script>

<style scoped>
.open {
  left: 0 !important;
}

.close {
  left: -45vw !important;
}

::-webkit-scrollbar {
  width: 12px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 6px;
}

::-webkit-scrollbar-thumb {
  background: linear-gradient(45deg, #4158D0, #C850C0);
  border-radius: 6px;
}

::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(45deg, #FFCC70, #C850C0);
}

div {
  scroll-behavior: smooth;
}

details {
  border: 1px solid #ddd;
  background-color: #fff;
}

details summary {
  padding: 0.75em 1em;
  cursor: pointer;
  font-size: 1.2em;
  text-align: center;
  margin: 0;
  background-color: #f9f9f9;
  border-radius: 6px 6px 0 0;
  border-bottom: 1px solid #ddd;
  list-style: none;
  outline: none;
  position: relative;
  transition: background-color 0.2s ease-in-out;
}

details summary:hover {
  background-color: #ececec;
}

details summary::-webkit-details-marker {
  display: none;
}

details summary::after {
  content: '▼';
  position: absolute;
  right: 1em;
  top: 50%;
  transform: translateY(-50%);
  font-size: 1.3em;
  font-weight: bold;
  color: #333;
}

details[open] summary::after {
  content: '▲';
  position: absolute;
  right: 1em;
  top: 50%;
  transform: translateY(-50%);
  font-size: 1.3em;
}

.details-content {
  animation: fade_in 0.3s ease-in-out;
}

@keyframes fade_in {
  from {
    opacity: 0;
  }

  to {
    opacity: 1;
  }
}

#menu {
  position: fixed;
  top: 0px;
  left: -32vw;
  width: 30vw;
  height: 95vh;
  font-family: Arial, sans-serif;
  overflow-y: auto;
  overflow-x: hidden;
  border: 1px solid #ddd;
  padding: 20px;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  background-color: white;
  transition: left 0.5s ease-in-out;
  z-index: 1;
}
</style>
