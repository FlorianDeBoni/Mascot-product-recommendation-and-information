<!-- The component display and edit the prompt for attribute extraction -->

<template>
  <div class="fancy-card">
    <!-- Header -->
    <details>
      <summary class="custom-summary">
        <HelpButton class="help-button"
          :style="'z-index: 11;'"
          position_text="50%"
          position_arrow="50%"
          text="This section is made to edit the base prompts used to extract keywords from the query. Note that the last part specifying the format as Python list is useful for computation (therefore don't modify it if you are not sure). Each prompt aimed at extracting keywords related to the given attributes. You can observe the extracted keywords in the 'Extracted keywords' tab in the side bar on the left once you press the 'Generate Products' button in the section above.">
        </HelpButton>
        <div class="card-title">
          Prompts for extraction
        </div>
        <span class="toggle-arrow">▼</span>
      </summary>
      <!-- Content: headers for the tabs -->
      <ul class="tab-list">
        <li v-for="(attribute, index) in attributes" :key="index" :class="{ active: active_tab === index }"
          @click="active_tab = index" style="font-size: 70%;">
          {{ attribute }}
        </li>
      </ul>
      <!-- Content of the given tabs -->
      <div class="tab-content">
        <div v-for="(_, index) in prompts" :key="index" v-show="active_tab === index" class="tab-pane">
          <textarea :id="attributes[index]" class="fancy-textarea" v-model="prompts[index]"
            :placeholder="`Enter prompt for ${attributes[index]} extraction...`">
          </textarea>
          <div style="width: 100%;">
            <StructureFields :ref="'structure'+attributes[index]" tool="recommendation" sub_tool="extractedKeywords" position_arrow="50%" position_text="50%" :z_index="100"></StructureFields>
          </div>
        </div>
      </div>
    </details>
  </div>
</template>

<script>
import axios from 'axios';
import HelpButton from '../shared/HelpButton.vue';
import StructureFields from '../shared/StructureFields.vue';
import { marked } from 'marked';

export default {
  name: "FancyTabs",
  components: {
    HelpButton,
    StructureFields,
  },
  data() {
    return {
      is_collapsed: false,
      active_tab: 0,
      attributes: [
        "Product type",
        "Product range",
        "Available colors",
        "Certification",
        "Features",
        "Industry name",
        "Customer segment",
        "Materials",
        "Quality number",
      ],
      prompts : [],
    };
  },
  async mounted() {
    const response = await axios.get(`${process.env.VUE_APP_BACKEND_URL}/recommendation/fetch_prompts_area`);
    this.prompts = [
      response.data.type,
      response.data.range,
      response.data.colors,
      response.data.certification,
      response.data.features,
      response.data.industry,
      response.data.customer_segment,
      response.data.materials,
      response.data.quality_number,
    ]
  },
  methods: {
    renderMarkdown(text) {
      return marked(text || '');
    }
  }
};
</script>

<style scoped>
.fancy-card {
  width: 50vw;
  margin: 40px auto;
  border-radius: 8px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  background: #fff;
  font-family: 'Arial', sans-serif;
}

.card-title {
  background-color: #4caf50;
  color: #fff;
  font-size: 1.4em;
  text-align: center;
  padding: 1rem;
  font-weight: bold;
}

.tab-list {
  list-style: none;
  display: flex;
  margin: 0;
  padding: 0;
  border-bottom: 2px solid #ddd;
  background-color: #f9f9f9;
}

.tab-list li {
  flex: 1;
  display: flex; /* Enable flex on li */
  justify-content: center; /* Center horizontally */
  align-items: center;     /* Center vertically */
  height: 2.5rem;          /* Ensure there's height to center within */
  cursor: pointer;
  border-right: 1px solid #ddd;
  transition: background-color 0.2s ease;
  font-weight: bold;
  color: #333;
  font-size: 70%;
  text-align: center;
}

.tab-list li:last-child {
  border-right: none;
}

.tab-list li:hover {
  background-color: #e1f0e1;
}

.tab-list li.active {
  background-color: #4caf50;
  color: white;
}

.tab-content {
  padding: 1rem;
  height: auto;
  align-items: center;
  text-align: center;
}

.tab-pane {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  align-items: center;
  text-align: center;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }

  to {
    opacity: 1;
  }
}

.fancy-textarea {
  width: 100%;
  height: 40vh;
  background: linear-gradient(135deg, #1f1f1f, #2d2d2d);
  border: 1px solid #555;
  border-radius: 8px;
  font-size: 1.1em;
  line-height: 1.5em;
  padding: 10px 15px;
  color: #f0f0f0;
  resize: none;
  overflow-y: auto;
  box-sizing: border-box;
  outline: none;
  transition: border-color 0.3s, box-shadow 0.3s;
  text-align: justify;
}

.fancy-textarea:focus {
  box-shadow: 0 0 5px rgba(76, 175, 80, 0.3);
}

.fancy-textarea::-webkit-scrollbar {
  width: 6px;
}

.fancy-textarea::-webkit-scrollbar-track {
  background: #3c3c3c;
  border-radius: 3px;
}

.fancy-textarea::-webkit-scrollbar-thumb {
  background: #666;
  border-radius: 3px;
}

.fancy-textarea::-webkit-scrollbar-thumb:hover {
  background: #888;
}

.fancy-textarea:disabled {
  background-color: #3c3c3c;
  color: #999;
}

summary::-webkit-details-marker {
  display: none;
}

.custom-summary {
  background-color: #4caf50;
  display: flex;
  align-items: center;
  cursor: pointer;
  position: relative;
  justify-content: center;
}

.toggle-arrow {
  position: absolute;
  right: 1rem;
  font-size: 2em;
  color: #333;
}

.help-button {
  position: absolute;
  left: 0.25vw;
  scale: 0.9;
  z-index: 10;
}

:deep(details[open] .toggle-arrow) {
  transform: rotate(180deg);
}

.structure-fields-wrapper {
  flex: 1 1 50%;
  overflow: visible;
}

</style>
