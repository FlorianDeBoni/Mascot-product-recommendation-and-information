<!-- The email output box -->

<template>
  <div class="messageBox">
    <div class="textInput" v-html="formatted_email_output"></div>
    <div class="buttonContainer">
      <button class="clearButton" @click="clear">Clear</button>
      <CopyButton :text_to_copy="formatted_email_output" class="copyButton"></CopyButton>
    </div>
  </div>
</template>

<script>
import CopyButton from './CopyButton.vue';

export default {
  components: {
    CopyButton
  },
  props: {
    // The text displayed on hover
    text: {
      type: String,
      required: true,
      default: '',
    }
  },
  emits: [
    "clear"
  ],
  data() {
    return {
      show_tooltip: false,
      message: '',
    };
  },
  computed: {
    formatted_email_output() {
      // Transform the text to highlight product url links
      if (!this.text) return '';
      let formatted = this.text.replace(/<a/g, "<a style='color: cyan'");
      return formatted;
    }
  },
  watch: {
    formatted_email_output() {
      this.scroll_to_bottom();
    }
  },
  methods: {
    clear() {
      // To clear the area
      this.$emit("clear");
    },
    scroll_to_bottom() {
      // To scroll to the bottom of the text during generation
      this.$nextTick(() => {
        const container = this.$el.querySelector('.textInput');
        if (container) {
          container.scrollTop = container.scrollHeight;
        }
      });
    }
  }
}
</script>

<style scoped>
.messageBox {
  width: 50vw;
  display: flex;
  align-items: flex-start;
  background-color: #2d2d2d;
  padding: 10px 15px;
  border-radius: 10px;
  border: 1px solid rgb(63, 63, 63);
  transition: border 0.3s;
}

.messageBox:focus-within {
  border: 1px solid rgb(110, 110, 110);
}

.textInput {
  text-align: justify;
  height: 35vh;
  flex: 1;
  background-color: transparent;
  outline: none;
  border: none;
  color: white;
  font-size: 1em;
  line-height: 1.6;
  padding-right: 10px;
  resize: none;
  overflow-y: auto;
  box-sizing: border-box;
}

.textInput::-webkit-scrollbar {
  width: 6px;
}

.textInput::-webkit-scrollbar-track {
  background: #3c3c3c;
  border-radius: 3px;
}

.textInput::-webkit-scrollbar-thumb {
  background: #666;
  border-radius: 3px;
}

.textInput::-webkit-scrollbar-thumb:hover {
  background: #888;
}

.textInput:disabled {
  background-color: #3c3c3c;
  color: #999;
}

.copyButton {
  align-self: flex-end;
  background-color: transparent;
  outline: none;
  border: 3px;
  display: flex;
  cursor: pointer;
  margin-bottom: 0px;
  margin-right: -9px;
  margin-left: 5px;
  transition: all 0.3s;
}

.buttonContainer {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 27.5vh;
  margin-left: 10px;
}

.clearButton {
  background: linear-gradient(135deg, #ff416c, #ff4b2b);
  /* Gradient from pink to red */
  color: white;
  font-weight: bold;
  padding: 5px 10px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.75em;
  box-shadow: 0 4px 8px rgba(255, 65, 108, 0.3);
  transition: all 0.3s ease-in-out;
  position: relative;
  overflow: hidden;
}

/* Hover effect */
.clearButton:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 12px rgba(255, 75, 43, 0.4);
}

/* Click effect */
.clearButton:active {
  transform: scale(0.95);
  box-shadow: 0 2px 6px rgba(255, 75, 43, 0.5);
}
</style>