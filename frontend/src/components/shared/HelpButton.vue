<!-- The help texts ? buttons -->

<template>
  <button class="faq-button">
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 512">
      <path
        d="M80 160c0-35.3 28.7-64 64-64h32c35.3 0 64 28.7 64 64v3.6c0 21.8-11.1 42.1-29.4 53.8l-42.2 27.1c-25.2 16.2-40.4 44.1-40.4 74V320c0 17.7 14.3 32 32 32s32-14.3 32-32v-1.4c0-8.2 4.2-15.8 11-20.2l42.2-27.1c36.6-23.6 58.8-64.1 58.8-107.7V160c0-70.7-57.3-128-128-128H144C73.3 32 16 89.3 16 160c0 17.7 14.3 32 32 32s32-14.3 32-32zm80 320a40 40 0 1 0 0-80 40 40 0 1 0 0 80z">
      </path>
    </svg>
    <span class="tooltip">{{ text }}</span>
  </button>
</template>

<script>
export default {
  props: {
    text: {
      // The help text displayed
      type: String,
      required: true,
      default: "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum",
    },
    position_text: {
      // The position of the text relativaly to the button
      type: String,
      required: true,
      default: "50%"
    },
    position_arrow: {
      // The position of the arrow
      type: String,
      required: true,
      default: "50%"
    }
  },
};
</script>

<style scoped>
.faq-button {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  border: none;
  background-color: #ffe53b;
  background-image: linear-gradient(147deg, #ffe53b 0%, #ff2525 74%);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 0px 10px 10px rgba(0, 0, 0, 0.15);
  position: relative;
}

.faq-button svg {
  height: 1.5em;
  fill: white;
}

.tooltip {
  position: absolute;
  top: 40px;
  left: v-bind(position_text);
  transform: translateX(-50%);
  width: 250px;
  max-width: 300px;
  text-align: justify;
  opacity: 0;
  background-color: #2c3e50;
  color: #ecf0f1;
  padding: 10px 15px;
  border-radius: 8px;
  transition: opacity 0.2s ease-in-out, transform 0.2s ease-in-out;
  font-size: 14px;
  line-height: 1.4;
  box-shadow: 0px 5px 10px rgba(0, 0, 0, 0.3);
  z-index: 10;
  cursor: text;
  user-select: text;
  pointer-events: none;
}

.tooltip::before {
  position: absolute;
  content: "";
  width: 10px;
  height: 10px;
  background-color: #2c3e50;
  transform: rotate(45deg);
  top: -5px;
  left: v-bind(position_arrow);
  transform: translateX(-50%) rotate(45deg);
}

.faq-button:hover .tooltip,
.tooltip:hover {
  opacity: 1;
  transform: translateX(-50%) translateY(5px);
  pointer-events: auto;
}
</style>