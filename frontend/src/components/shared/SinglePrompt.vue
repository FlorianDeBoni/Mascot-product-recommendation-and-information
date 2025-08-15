<!-- The area in the main section to edit email redacion guidekines through a prompt -->

<template>
  <div class="fancy-card">
    <details>
      <!-- Header -->
      <summary class="custom-summary">
        <HelpButton class="help-button"
          :style="'z-index:' + z_index +';'"
          :position_text="position_text"
          :position_arrow="position_arrow"
          :text="help_text">
        </HelpButton>
        <div class="card-title">
          {{ title }}
        </div>
        <span class="toggle-arrow">▼</span>
      </summary>

      <!-- Tab Content -->
      <div class="tab-content">
        <div class="tab-pane">          
          <textarea :id="'prompt-area-'+title" class="fancy-textarea-prompt" v-model="prompt"
            :placeholder="'Enter prompt for ' + title + '...'"></textarea>
          <div v-if="tool!='null'">
            <StructureFields ref="structure" :tool="tool" :sub_tool="sub_tool" :position_arrow="position_arrow" :position_text="position_text" :z_index="z_index"></StructureFields>
          </div>
        </div>
      </div>
    </details>
  </div>
</template>

<script>
import axios from 'axios';
import HelpButton from '../shared/HelpButton.vue';
import StructureFields from './StructureFields.vue';

export default {
  name: "FancyTab",
  components: {
    HelpButton,
    StructureFields,
  },
  props: {
    title: {
      // The title for this prompt
      type: String,
      required: true,
      default: "Placeholder",
    },
    help_text: {
      // The help text appearing when hovering the Help Button
      type: String,
      required: true,
      default: "Placeholder",
    },

    // For loading the prompt
    dir: {
      type: String,
      required: true,
      default: null,
    },
    prompt_name: {
      type: String,
      required: true,
      default: null,
    },

    // For loading the structure field description
    tool: {
      type: String,
      required: true,
      default: "",
    },
    sub_tool: {
      type: String,
      required: true,
      default: "",
    },

    position_text: {
      type: String,
      default: "50%",
      required: true,
    },
    position_arrow: {
      type: String,
      default: "50%",
      required: true,
    },
    z_index: {
      type: Number,
      default: 1,
      required: true,
    }
  },
  data() {
    return {
      is_collapsed: false,
      prompt: null,
    };
  },
  async mounted() {
    this.$nextTick(async () => {
      const response = await axios.get(`${process.env.VUE_APP_BACKEND_URL}/fetch_prompt?dir=${this.dir}&prompt_name=${this.prompt_name}`);
      this.prompt = response.data.prompt;
    });
  }
};
</script>

<style scoped>
.fancy-card {
  width: 100%;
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
  text-align: center;
  padding: 0.8rem 0;
  cursor: pointer;
  border-right: 1px solid #ddd;
  transition: background-color 0.2s ease;
  font-weight: bold;
  color: #333;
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
}

.tab-pane {
  height: auto;
  animation: fadeIn 0.3s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }

  to {
    opacity: 1;
  }
}

.fancy-textarea-prompt {
  width: 100%;
  height: 40vh;
  text-align: justify;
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
}

.fancy-textarea-prompt:focus {
  box-shadow: 0 0 5px rgba(76, 175, 80, 0.3);
}

.fancy-textarea-prompt::-webkit-scrollbar {
  width: 6px;
}

.fancy-textarea-prompt::-webkit-scrollbar-track {
  background: #3c3c3c;
  border-radius: 3px;
}

.fancy-textarea-prompt::-webkit-scrollbar-thumb {
  background: #666;
  border-radius: 3px;
}

.fancy-textarea-prompt::-webkit-scrollbar-thumb:hover {
  background: #888;
}

.fancy-textarea-prompt:disabled {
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

:deep(details[open] .toggle-arrow) {
  transform: rotate(180deg);
}

.help-button {
  position: absolute;
  left: 0.25vw;
  scale: 0.9;
  z-index: 10;
}
</style>