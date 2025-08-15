<template>
  <div class="field-list">
    <HelpButton class="help-button"
          :style="'z-index:' + z_index +';'"
          :position_text="position_text"
          :position_arrow="position_arrow"
          text="This section is made to edit the base description for each field of the structured output. This is used to format the output returned by the LLM and that will be handled in the process.">
    </HelpButton>
    <h3>Structured Output:</h3>
    <div v-for="(field, index) in fields" :key="index" class="field-row">
      <div class="field-title">{{ field.title }}</div>
      <textarea
        :id="id+index"
        class="field-textarea"
        v-model="field.value"
        placeholder="Your field description..."
        rows="3"
      ></textarea>
    </div>
  </div>
</template>

<script>
import HelpButton from "./HelpButton.vue";
import { v4 as uuidv4 } from 'uuid';
import axios from "axios";

export default {
  components: {
    HelpButton
  },
  props: {
      tool: {
        type: String,
        default: "",
        required: true,
      },
      sub_tool:{
        type: String,
        default: "",
        required: true,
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
      fields: null,
      id: uuidv4(),
    };
  },
  async mounted() {
    this.$nextTick(async () => {
      const response = await axios.get(`${process.env.VUE_APP_BACKEND_URL}/fetch_structures?tool=${this.tool}&sub_tool=${this.sub_tool}`);
      this.fields = response.data["structure"];
    });
  }
};
</script>

<style scoped>
.field-row {
  display: flex;
  align-items: flex-start; /* Top-align items */
  width: 100%;
  gap: 10px;
  margin-bottom: 10px;
}

.field-title {
  min-width: 150px;
  flex-shrink: 0;
  padding-top: 2.5em;
  align-items: center;
  text-align: center;
  font-weight: bold;
  white-space: nowrap;
}

.field-textarea {
  flex-grow: 1;
  height: 5em;
  padding: 8px;
  border: 1px solid #d1d1d1;
  background: linear-gradient(135deg, #1f1f1f, #2d2d2d);
  color: #f0f0f0;
  border-radius: 8px;
  resize: none;
  font-size: 1.1em;
  line-height: 1.5em;
  font-family: inherit;
  box-sizing: border-box;
}

.field-textarea::-webkit-scrollbar {
  width: 6px;
}

.field-textarea::-webkit-scrollbar-track {
  background: #3c3c3c;
  border-radius: 3px;
}

.field-textarea::-webkit-scrollbar-thumb {
  background: #666;
  border-radius: 3px;
}

.field-textarea::-webkit-scrollbar-thumb:hover {
  background: #888;
}

.field-list {
  position: relative;
  overflow: visible;
  border-radius: 8px;
  max-width: 100%;
  margin: 0 auto;
  border: 2px solid black;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 15px;
  justify-content: center;
  align-items: center;
  background-color: #eeeeee;
}

.help-button {
  position: absolute;
  top: 10px;
  left: 10px;
  scale: 0.9;
  z-index: 10;
}

</style>
