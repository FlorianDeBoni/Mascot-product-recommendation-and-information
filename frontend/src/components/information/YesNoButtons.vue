<template>
    <div class="button-container">
      <button class="yes-button" @click="emitValue('yes')">Yes</button>
      <button class="no-button" @click="emitValue('no')">No</button>
    </div>
  </template>
  
  <script>
  export default {
    emits: ['clicked'],
    methods: {
      emitValue(selectedValue) {
        this.$emit('clicked', selectedValue);
      },
    },
  };
  </script>
  
  <style scoped>
  .button-container {
    display: flex;
    justify-content: center;
    gap: 1rem;
    margin: 1rem 0;
  }
  
  button {
    padding: 0.75rem 1.5rem;
    font-size: 1rem;
    border: none;
    border-radius: 0.5rem;
    cursor: pointer;
    transition: all 0.3s ease;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  }
  
  .yes-button {
    background-color: #4CAF50;
    color: white;
  }
  
  .yes-button:hover {
    background-color: #45a049;
  }
  
  .no-button {
    background-color: #f44336;
    color: white;
  }
  
  .no-button:hover {
    background-color: #d32f2f;
  }
  </style>
  