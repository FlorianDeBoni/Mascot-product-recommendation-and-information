<template>
  <div class="rating-wrapper">
    <div class="rating-title">How much do you trust the AI?</div>

    <div class="rating-container">
      <div class="radio-input">
        <label>
          <input
            value="1"
            name="value-radio"
            id="value-1"
            type="radio"
            @change="emitValue('1')"
            checked="true"
          />
          <span>1</span>
        </label>
        <label>
          <input
            value="2"
            name="value-radio"
            id="value-2"
            type="radio"
            @change="emitValue('2')"
          />
          <span>2</span>
        </label>
        <label>
          <input
            value="3"
            name="value-radio"
            id="value-3"
            type="radio"
            @change="emitValue('3')"
          />
          <span>3</span>
        </label>
        <span class="selection"></span>
      </div>

      <div class="rating-label-row">
        <span class="rating-label">Not much</span>
        <span class="rating-label">Very much</span>
      </div>
    </div>
  </div>
</template>


<script>
export default {
methods: {
  emitValue(selectedValue) {
    this.$emit('value', selectedValue);
  },
},
};
</script>

<style scoped>
.rating-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.rating-title {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 12px;
  text-align: center;
}

.rating-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.radio-input {
  --container_width: 150px;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 100px;
  background-color: #fff;
  width: var(--container_width);
  overflow: hidden;
  border: 2px solid black;
}

.radio-input input {
  display: none;
}

.radio-input label {
  width: 100%;
  padding: 10px;
  cursor: pointer;
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1;
  font-weight: 600;
  letter-spacing: -1px;
  font-size: 14px;
  color: #000;
  border-right: 1px solid black;
}

.radio-input label:last-child {
  border-right: none;
}

.selection {
  display: inline-block;
  position: absolute;
  height: 100%;
  width: calc(var(--container_width) / 3);
  z-index: 0;
  left: 0;
  top: 0;
  transition: 0.15s ease;
  background-color: #4caf50;
}

.radio-input label:nth-child(1):has(input:checked) ~ .selection {
  transform: translateX(calc(var(--container_width) * 0/3));
}

.radio-input label:nth-child(2):has(input:checked) ~ .selection {
  transform: translateX(calc(var(--container_width) * 1/3));
}

.radio-input label:nth-child(3):has(input:checked) ~ .selection {
  transform: translateX(calc(var(--container_width) * 2/3));
}

.rating-label-row {
  display: flex;
  justify-content: space-between;
  width: var(--container_width);
  padding: 0 4px;
}

.rating-label {
  font-weight: bold;
  font-size: 14px;
  color: #000;
  padding-left: 20px;
  padding-right: 20px;
}
</style>
