<!-- The slider in the menu sidebar -->

<template>
  <div>
    <label for="my_range" class="slider-label">
      {{ label }}:
      <span v-if="slider_value < max">{{ slider_value }}</span>
      <span v-else>All</span>
    </label>
    <div class="slider-container">
      <input id="my_range" class="slider" v-model="slider_value" :max="max" :min="min" type="range">
    </div>
  </div>
</template>

<script>
export default {
  props: {
    min: {
      // The minimum value that can be selected 
      type: Number,
      default: 1,
    },
    max: {
      // The maximum value that can be selected 
      type: Number,
      default: 50,
    },
    label: {
      // The label displayed next to the slider 
      type: String,
      default: 'Label',
    }
  },
  data() {
    return {
      slider_value: 5
    };
  }
};
</script>

<style scoped>
.slider-label {
  display: block;
  font-size: 16px;
  font-weight: bold;
  color: #333;
  text-align: center;
  margin-bottom: 3%;
}

.slider-container {
  display: flex;
  justify-content: center;
}

.slider {
  appearance: none;
  width: 70%;
  height: 10px;
  border-radius: 5px;
  background-image: linear-gradient(43deg, #4158D0 0%, #C850C0 46%, #FFCC70 100%);
  outline: none;
  opacity: 0.7;
  transition: opacity 0.2s;
}

.slider:hover {
  opacity: 1;
}

.slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background-image: linear-gradient(160deg, #4900f5 0%, #80D0C7 100%);
  cursor: pointer;
}

.slider::-moz-range-thumb {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background-image: linear-gradient(160deg, #0093E9 0%, #80D0C7 100%);
  cursor: pointer;
}
</style>
