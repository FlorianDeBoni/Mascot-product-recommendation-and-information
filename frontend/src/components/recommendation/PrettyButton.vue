<!-- A component for enhanced buttons -->

<template>
  <button class="nice-button" :style="{ backgroundColor: color }">
    {{ button_text }}
  </button>
</template>

<script>
export default {
  name: "nice_button",
  props: {
    button_text: {
      // The text displayed on the button
      type: String,
      default: "Placeholder",
    },
    color: {
      // The button color
      type: String,
      default: '#007bff',
    },
    hover_color: {
      // The button color when hovered
      type: String,
      default: '#0056b3',
    },
    active_color: {
      // The button color when clicked
      type: String,
      default: '#003f7f',
    },
    focus_color: {
      // The button outline color when clicked
      type: String,
      default: 'rgba(0, 123, 255, 0.5)',
    }
  },
};
</script>

<style scoped>
.nice-button {
  color: white;
  border: none;
  border-radius: 8px;
  padding: 10px 20px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  text-align: center;
  white-space: normal;
  word-wrap: break-word;
}

.nice-button:hover {
  background-color: v-bind(hover_color);
  box-shadow: 0px 6px 8px rgba(0, 0, 0, 0.2);
  transform: translateY(-2px);
}

.nice-button:active {
  background-color: v-bind(active_color);
  transform: translateY(0);
  box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.1);
}

.nice-button:focus {
  outline: none;
  box-shadow: 0px 0px 0px 3px v-bind(focus_color);
}
</style>