<!-- The attribute area where is displayed the matched attributes found from the keywords in the menu side bar -->

<template>
  <div class="checkbox-list">
    <input :id="'checked' + title" type="checkbox" style="pointer-events: all; opacity: 1;" v-model="attribute_checked"
      class="big-checkbox corner-check" />
    <details>
      <summary class="custom-summary">
        <h2 class="summary-title">{{ title }} ({{attribute_checked ? [...(exact_items || []), ...(semantic_items ||
          [])].filter(obj => obj.checked).length : 0}})</h2>
        <span class="toggle-arrow">▼</span>
      </summary>
      <div v-if="(exact_items.length + semantic_items.length) > 0" class="button-group" :class="{ disabled: !attribute_checked }">
        <button class="action-button" @click="select_all">Select All</button>
        <button class="action-button" @click="unselect_all">Unselect All</button>
        <button class="action-button" @click="delete_all">Delete All</button>
      </div>
      <div v-if="(exact_items.length + semantic_items.length) > 0">
        <div v-for="(exact_item, index) in exact_items" :key="index" class="checkbox-exact" :class="{ disabled: !attribute_checked }">
          <label>
            <input :id="'exact-' + exact_item.value" type="checkbox" :value="exact_item.value" v-model="exact_item.checked" />
            <span class="spanhover">{{ exact_item.value }}</span>
          </label>
          <DeleteButton @click="delete_item(index, 'exact')"></DeleteButton>
        </div>
        <div v-for="(semantic_item, index) in this.semantic_items" :key="index" class="checkbox-semantic" :class="{ disabled: !attribute_checked }">
          <label>
            <input :id="'semantic-' + semantic_item.value" type="checkbox" :value="semantic_item.value" v-model="semantic_item.checked"/>
            <span class="spanhover">{{ semantic_item.value }}</span>
          </label>
          <DeleteButton @click="delete_item(index, 'semantic')"></DeleteButton>
        </div>
        <div class="adding-container">
          <AddButton @submitted="add_item"></AddButton>
        </div>
      </div>
      <div class="no-elements" v-else>
        No elements entered
        <div class="adding-container">
          <AddButton @submitted="add_item"></AddButton>
        </div>
      </div>
    </details>
  </div>
</template>

<script>
import DeleteButton from './DeleteButton.vue';
import AddButton from './AddButton.vue';
import axios from 'axios';

export default {
  components: {
    DeleteButton,
    AddButton
  },
  emits: ['loading'],
  props: {
    max: {
      // The maximum number overall of elements that can be found in one single request (when option is greater than this, you can have any number of attributes that can be retrieved in one request)
      type: Number,
      default: 30
    },
    option: {
      // The maximum number of attributes that can be retrieved in one single request
      type: Number,
      default: 5
    },
    title: {
      // The attribute type title
      type: String,
      default: 'My Checkbox List'
    },
    parent_loading: {
      // Indicate if something is loading in the parent component
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      attribute_checked: true,
      loading: false,
      keyword: '',
      exact_items: [],
      semantic_items: [],
    };
  },
  methods: {
    delete_item(index, type) {
      // To delete an item
      if (type === 'exact') {
        this.exact_items.splice(index, 1);
      } else if (type === 'semantic') {
        this.semantic_items.splice(index, 1);
      }
    },
    async add_item(message) {
      // To make a request to add new attributes (it adds only the attributes that wasn't already in the list)
      if (message.trim().length !== 0) {
        if (!this.parent_loading && !this.loading) {
          this.loading = true;
          this.$emit('loading', true);
          await this.$nextTick();
          let attribute_name;
          if (this.title === 'Features') {
            attribute_name = 'features';
          } else if (this.title === 'Available colors') {
            attribute_name = 'available_colors';
          } else if (this.title === 'Product type') {
            attribute_name = 'product_type';
          } else if (this.title === 'Certification') {
            attribute_name = 'certification';
          } else if (this.title === 'Product range') {
            attribute_name = 'product_range';
          } else if (this.title === 'Industry name') {
            attribute_name = 'industry_name';
          } else if (this.title === 'Customer segment') {
            attribute_name = 'customer_segment';
          } else if (this.title === 'Materials') {
            attribute_name = 'materials';
          } else if (this.title === 'Quality number') {
            attribute_name = 'quality_number';
          }
          // Make a request to the backend
          const form_data_generate = new URLSearchParams();
          form_data_generate.append('input', message);
          form_data_generate.append('attribute_name', attribute_name);
          form_data_generate.append('max', 5);
          const response = await axios.post(
            `${process.env.VUE_APP_BACKEND_URL}/recommendation/generate_attributes`, form_data_generate, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}}
          );
          // Add a log to the sheet
          const now = new Date();
          const readable_date_time = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()} ` +
            `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}`;

          const values = [
              [now.getTime(),
                readable_date_time,
                attribute_name,
                message,
              [...response.data.exact_attributes, ...response.data.semantic_attributes]]
            ];
          const form_data_sheet = new URLSearchParams();
          form_data_sheet.append('sheetID', process.env.VUE_APP_SHEET_ID);
          form_data_sheet.append('range', 'Attributes Request');
          form_data_sheet.append('values', JSON.stringify(values));
          axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/sheet`, form_data_sheet, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
          const new_exact_attributes = response.data.exact_attributes.map((obj) => ({
            ...obj,
            checked: true
          }));
          const existing_values = new Set([...this.exact_items, ...this.semantic_items].map((item) => item.value));
          const exact_unique_values = new_exact_attributes.filter(
            (item) => !existing_values.has(item.value)
          ); 

          const new_semantic_attributes = response.data.semantic_attributes.map((obj) => ({
            ...obj,
            checked: true
          }));
          const semantic_unique_values = new_semantic_attributes.filter(
            (item) => !existing_values.has(item.value)
          );

          const form_data_filter = new URLSearchParams();
          form_data_filter.append("message", message);
          form_data_filter.append("exact_matches", JSON.stringify(exact_unique_values));
          form_data_filter.append("semantic_matches", JSON.stringify(semantic_unique_values));
          form_data_filter.append("attribute_name", attribute_name);
          let prompt = this.$parent.$parent.$refs.context_filter.prompt;
          if (prompt.trim() == '') prompt = '';
          form_data_filter.append("prompt", prompt);
          let structure = this.$parent.$parent.$refs.context_filter.$refs.structure.fields[0].value;
          if (structure.trim() == '') structure = '';
          form_data_filter.append("structure", structure);
          const response_filter = await axios.post(
            `${process.env.VUE_APP_BACKEND_URL}/recommendation/filter_one_with_context`, form_data_filter, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}}
          );

          this.exact_items.push(...response_filter.data.exact);
          this.semantic_items.push(...response_filter.data.semantic);

          this.loading = false;
          this.$emit('loading', false);
        }
      }
    },
    select_all() {
      // Select all items (check all their checkboxes)
      this.exact_items.forEach((item) => {
        item.checked = true;
      });
      this.semantic_items.forEach((item) => {
        item.checked = true;
      });
    },
    unselect_all() {
      // Unselect all items (uncheck all their checkboxes)
      this.exact_items.forEach((item) => {
        item.checked = false;
      });
      this.semantic_items.forEach((item) => {
        item.checked = false;
      });
    },
    delete_all() {
      // Clear the list
      this.exact_items = [];
      this.semantic_items = [];
    }
  }
};
</script>

<style scoped>
.checkbox-list {
  position: relative;
  font-family: Arial, sans-serif;
  max-width: 400px;
  margin: 20px auto;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 5px;
  background-color: #f9f9f9;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.disabled {
  pointer-events: none;
  opacity: 0.6;
}

.corner-check {
  position: absolute;
  top: 20px;
  left: 20px;
  transform: scale(2);
  margin: 0;
  cursor: pointer;
}

.title {
  margin: 0;
  font-size: 22px;
  font-weight: bold;
  color: #333;
}

.button-group {
  margin-top: 15px;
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

.checkbox-exact {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
  padding: 5px 10px;
  background-color: #ffffff;
  border: 1px solid #ddd;
  border-radius: 5px;
  transition: background-color 0.2s ease-in-out;
}

.checkbox-exact:hover {
  background-color: #f0f0f0;
  cursor: pointer;
}

.checkbox-exact input[type='checkbox'] {
  margin-right: 10px;
  transform: scale(1.2);
}

.checkbox-exact input[type='checkbox']:hover {
  cursor: pointer;
}

.checkbox-semantic {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
  padding: 5px 10px;
  background-color: #eae8e8;
  border: 1px solid #ddd;
  border-radius: 5px;
  transition: background-color 0.2s ease-in-out;
}

.checkbox-semantic:hover {
  background-color: #d6d6d6;
  cursor: pointer;
}

.checkbox-semantic input[type='checkbox'] {
  margin-right: 10px;
  transform: scale(1.2);
}

.checkbox-semantic input[type='checkbox']:hover {
  cursor: pointer;
}

.spanhover:hover {
  cursor: pointer;
}

.adding-container {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  margin-top: 15px;
}

.add-input {
  border: 2px solid #ccc;
  border-radius: 20px;
  padding: 8px 12px;
  font-size: 14px;
  width: 60%;
  outline: none;
  transition: border-color 0.3s ease, box-shadow 0.3s ease;
  margin-bottom: 7px;
}

.add-input:focus {
  border-color: #4caf50;
  box-shadow: 0 0 5px rgba(76, 175, 80, 0.4);
}

.add-input::placeholder {
  color: #999;
  font-style: italic;
}

.adding-container button {
  font-size: 16px;
  padding: 8px 12px;
  border-radius: 5px;
  border: none;
  background-color: #4caf50;
  color: white;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.adding-container button:hover {
  background-color: #45a049;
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

summary::-webkit-details-marker {
  display: none;
}

.custom-summary {
  margin-left: 20px;
  display: flex;
  align-items: center;
  cursor: pointer;
}

.summary-title {
  flex: 1;
  margin: 0;
  text-align: center;
  font-size: 22px;
  font-weight: bold;
  color: #333;
}

.toggle-arrow {
  margin-left: auto;
  font-size: 1.2em;
  color: #333;
}

:deep(details[open] .toggle-arrow) {
  transform: rotate(180deg);
}
</style>
