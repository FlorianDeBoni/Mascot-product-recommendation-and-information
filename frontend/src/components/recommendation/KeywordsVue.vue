<!-- The keywords area for a given attribute in the side menu -->

<template>
  <div class="checkbox-list">
    <details>
      <summary class="custom-summary">
        <h2 class="summary-title">{{ title }} ({{ this.items.length }})</h2>
        <span class="toggle-arrow">▼</span>
      </summary>
      <div v-if="items.length > 0">
        <div v-for="(item, index) in items" :key="index" class="checkbox-item">
          <span style="height:1.25em;align-items: center; cursor: default;">{{ item }}</span>
        </div>
      </div>
      <div class="no-elements" v-else>
        No keywords found
      </div>
    </details>
  </div>
</template>
  
<script>
  export default {
    props: {
      title: {
        // The title of the attribute type
        type: String,
        default: 'PLACEHODER TITLE'
      },
    },
    data() {
      return {
        items:[]
      }
    }
  }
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
    margin-top:15px;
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
  
  .checkbox-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top:5px;
    margin-bottom: 5px;
    padding: 5px 10px;
    background-color: #ffffff;
    border: 1px solid #ddd;
    border-radius: 5px;
    transition: background-color 0.2s ease-in-out;
  }
  
  .checkbox-item:hover {
    background-color: #f0f0f0;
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
  