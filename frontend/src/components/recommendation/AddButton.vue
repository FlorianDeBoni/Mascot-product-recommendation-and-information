<!-- The add attributes area in the sidebar menu -->

<template>
  <div class="search-container">
    <!-- Text area for input text -->
    <textarea :id="unique_id" v-model="search_query" placeholder="Your attribute description here..." class="search-textarea"
      rows="3" @keydown.enter.prevent="handle_enter"></textarea>

    <!-- Search button to launch the search -->
    <button @click.prevent="handle_search" class="search-button">
      Search new attributes
    </button>
  </div>
</template>

<script>
import { v4 as uuidv4 } from 'uuid';

export default {
  name: "search_component",
  emits: ["submitted"],
  data() {
    return {
      search_query: "",
      unique_id: uuidv4(),
    };
  },
  methods: {
    handle_search() {
      // To emit the message to start the search in the parent component
      if (this.search_query.trim().length != 0) {
        this.$emit("submitted", this.search_query);
      }
    },
    handle_enter(event) {
      if (event.ctrlKey || event.metaKey) {
        this.search_query += '\n';
      } else {
        this.handle_search();
      }
    }
  },
};
</script>

<style scoped>
/* Styling for the container */
.search-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 8px;
  max-width: 400px;
  margin: 0 auto;
  background-color: #f9f9f9;
  box-shadow: 0px 4px 8px rgba(0, 0, 0, 0.1);
}

/* Textarea styling */
.search-textarea {
  width: 100%;
  padding: 10px;
  font-size: 14px;
  border: 1px solid #ccc;
  border-radius: 4px;
  resize: none;
  box-shadow: inset 0px 1px 3px rgba(0, 0, 0, 0.1);
  font-family: Arial, sans-serif;
}

/* Styling for the scrollbar */
.search-textarea::-webkit-scrollbar {
  width: 6px;
}

.search-textarea::-webkit-scrollbar-track {
  background: #c9c9c9;
  border-radius: 3px;
}

.search-textarea::-webkit-scrollbar-thumb {
  background: #666;
  border-radius: 3px;
}

.search-textarea::-webkit-scrollbar-thumb:hover {
  background: #888;
}

.search-textareadisabled {
  background-color: #3c3c3c;
  color: #999;
}

/* Button styling */
.search-button {
  padding: 10px 20px;
  font-size: 16px;
  color: white;
  background-color: #007bff;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.search-button:hover {
  background-color: #0056b3;
}
</style>
