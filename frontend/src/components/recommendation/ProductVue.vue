<!-- The product section in the side menu -->

<template>
  <div v-if="products.length > 0">
    <div class="button-group">
      <button class="action-button" @click="select_all">Select All</button>
      <button class="action-button" @click="unselect_all">Unselect All</button>
      <button class="action-button" @click="delete_all">Delete All</button>
    </div>
    <div v-for="(product, index) in products" :key="index" class="product-card">
      <div class="checkbox-wrapper">
        <input :id="'Product' + (index + 1) + ':' + product.Type[0] + '-' + product.Range[0]" type="checkbox" v-model="product.checked" />
        <label :for="'Product' + (index + 1) + ':' + product.Type[0] + '-' + product.Range[0]" class="product-title">Product {{ index + 1 }}: {{ product.Type[0] }} - {{ product.Range[0] }}</label>
      </div>
      <img :src="get_image(product)">
      <div style="height: 3vh;"></div>
      <details @toggle="toggle_arrow">
        <summary style="text-align: center; font-size: 1.5em; cursor: pointer;">
          <div>
            Matched attributes ({{ get_number_matched(product) }})
          </div>
        </summary>
        <div v-for="(attribute, attribute_index) in attributes" :key="attribute_index">
          <div v-if="product[attribute].length > 0">
            <h3>{{ attribute }}:</h3>
            <div v-for="(elt, elt_index) in product[attribute]" :key="elt_index"
              :class="is_highlighted(elt, attribute) ? 'highlighted-attribute' : 'normal-attribute'">
              {{ elt }}
            </div>
          </div>
        </div>
      </details>
      <div style="height: 3vh;"></div>
      <details @toggle="toggle_arrow">
        <summary style="text-align: center; font-size: 1.5em; cursor: pointer;">
          <div>
            Description
          </div>
        </summary>
        <p class="product-description">{{ product.description }}</p>
        <p class="product-id">ID: {{ product.id }}</p>
      </details>
      <div style="height: 3vh;"></div>
      <a :href="product.link" target="_blank" class="product-link">
        View Product
      </a>
      <DeleteButton @click="delete_product(index)" class="delete-button"></DeleteButton>
    </div>
  </div>
  <div v-else class="no-elements">
    No products found
  </div>
</template>

<script>
import DeleteButton from './DeleteButton.vue';

export default {
  name: 'ProductCard',
  components: { DeleteButton },
  data() {
    return {
      products: [],
      attributes: ["Type",
                  "Range",
                  "Colors",
                  "Certifications",
                  "Features",
                  "Industry name",
                  "Customer segment",
                  "Materials",
                  "Quality number",
                ],
    }
  },
  methods: {
    select_all() {
      // To select all products
      this.products.forEach((item) => {
        item.checked = true;
      });
    },
    unselect_all() {
      // To unselect all products
      this.products.forEach((item) => {
        item.checked = false;
      });
    },
    delete_all() {
      // To delete all products
      this.products = [];
    },
    delete_product(index) {
      // To delete a specific product
      this.products.splice(index, 1);
    },
    is_highlighted(elt, attribute) {
      // Returns a boolean set to true if the given attribute of a specific product should be highlighted or npt
      const translation = {
        "Type": "product_type",
        "Range": "product_range",
        "Colors": "available_colors",
        "Certifications": "certification",
        "Features": "features",
        "Industry name": "industry_name",
        "Customer segment": "customer_segment",
        "Materials": "materials",
        "Quality number": "quality_number",
      }
      if (this.$parent.$refs[translation[attribute]].attribute_checked) {
        const attributes = [...this.$parent.$refs[translation[attribute]].exact_items, ...this.$parent.$refs[translation[attribute]].semantic_items].filter(obj => (obj.checked)).map(obj => obj.value);
        return attributes.includes(elt);
      }
      else {
        return false;
      }
    },
    get_image(product) {
      for (let color of product.Colors) {
        if (this.is_highlighted(color, "Colors")) {
          return product.image[color];
        }
      }
      return product.image[product.Colors[0]];
    },
    get_number_matched(product) {
      const attributes = ["Type", "Range", "Colors", "Certifications", "Features", "Industry name", "Customer segment", "Materials", "Quality number",];
      let res = 0;
      attributes.forEach(attribute => {
        for (let elt of product[attribute]) {
          if (this.is_highlighted(elt, attribute)) res += 1;
        }
      });
      return res;
    },
  },
};
</script>

<style scoped>
.product-card {
  position: relative;
  font-family: Arial, sans-serif;
  max-width: 350px;
  margin: 20px auto;
  padding: 20px;
  background: linear-gradient(145deg, #f5f7fa, #c3cfe2);
  border-radius: 15px;
  border: 1px solid #eee;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease, box-shadow 0.3s ease, background 0.3s ease;
}

.product-card:hover {
  transform: scale(1.03);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
  background: linear-gradient(145deg, #e6ecf1, #b2bdd2);
}

.checkbox-wrapper {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.checkbox-wrapper input[type='checkbox'] {
  width: 20px;
  height: 20px;
  margin-right: 10px;
  border: 2px solid #333;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.checkbox-wrapper input[type='checkbox']:hover {
  border-color: #007bff;
}

.product-title {
  margin: 0;
  font-size: 1.2em;
  font-weight: 600;
  color: #333;
}

.product-description {
  margin: 8px 0;
  font-size: 0.95em;
  color: #444;
  text-align: justify;
  line-height: 1.4;
}

.product-id {
  margin: 0 0 12px;
  font-size: 0.9em;
  color: #666;
  font-style: italic;
}

.product-link {
  display: inline-block;
  color: #007bff;
  text-decoration: none;
  font-weight: 500;
  margin-top: 8px;
  border: 1px solid #007bff;
  padding: 6px 10px;
  border-radius: 25px;
  transition: background-color 0.3s ease, color 0.3s ease, box-shadow 0.3s ease;
}

.product-link:hover {
  background-color: #007bff;
  color: #fff;
  text-decoration: none;
  box-shadow: 0 3px 8px rgba(0, 123, 255, 0.2);
}

.delete-button {
  position: absolute;
  bottom: 20px;
  right: 20px;
}

.no-elements {
  margin-bottom: 5px;
  font-size: 1.2em;
  margin-top: 1rem;
  line-height: 1.5;
  color: #777;
  font-style: italic;
  display: flex;
  width: 100%;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
}

.button-group {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-bottom: 15px;
}

.action-button {
  background-color: #4caf50;
  color: white;
  border-radius: 5px;
  padding: 8px 14px;
  border: none;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.2s ease;
}

.action-button:hover {
  background-color: #45a049;
}

.action-button:focus {
  outline: none;
  box-shadow: 0 0 3px #45a049;
}

details {
  border: 1px solid transparent;
  background-color: transparent;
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
  display: list-item;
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
  transition: transform 0.2s ease-in-out;
}

details[open]>summary::after {
  content: '▲';
}

.product-card img {
  width: 100%;
  height: auto;
  object-fit: cover;
  border-radius: 10px;
  display: block;
  margin: 10px auto;
}

.matched-attributes {
  margin: 1rem 0;
  padding: 1rem;
  background-color: #f7f9fc;
  border-radius: 10px;
  border: 1px solid #ddd;
}

.matched-attributes h3 {
  margin-top: 0.5rem;
  margin-bottom: 0.25rem;
  font-size: 1.1em;
  font-weight: 600;
  color: #333;
}

.normal-attribute {
  color: #555;
  margin: 3px 0;
}

.highlighted-attribute {
  background-color: #d4fcdc;
  border-left: 3px solid #4caf50;
  padding: 4px 8px;
  margin: 5px 0;
  border-radius: 4px;
  font-weight: 500;
}
</style>