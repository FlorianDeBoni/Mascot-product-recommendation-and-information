<template>
    <div class="id-field">
      <input
        id="message-input"
        type="text"
        v-model="message"
        :placeholder="placeholder"
        @input="sanitizeInput"
        @keydown.enter.prevent="handleEnter"
      />
      <button class="button-confirm" @click="confirm_message">Confirm</button>
      <button class="button-cancel" @click="cancel_message">Ignore</button>
    </div>
  </template>
  
  <script>
  export default {
    name: 'IDField',
    emits: ['ID_submit', 'ID_cancel'],
    props: {
      placeholder: {
        type: String,
        default: "Enter your ID here..."
      }
    },
    data() {
      return {
        message: ""
      };
    },
    methods: {
      confirm_message() {
        if (this.message.length !== 0) {
            this.$emit('ID_submit', this.message);
        }
      },
      cancel_message() {
          this.$emit('ID_cancel');
      },
      sanitizeInput(event) {
        let clean = event.target.value.replace(/[^0-9-Ff]/g, '').replace(/f/g, 'F');
        this.message = clean;
      },
      handleEnter() {
        this.confirm_message();
      }
    }
  };
  </script>
  
  <style scoped>
  .id-field {
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 0.5rem;
    max-width: 500px;
    margin: 1rem auto;
    font-family: Arial, sans-serif;
  }
  
  input[type="text"] {
    flex: 1;
    padding: 0.5rem;
    font-size: 1rem;
    border: 1px solid #ccc;
    border-radius: 6px;
  }
  
  .button-confirm {
    padding: 0.5rem 1rem;
    font-size: 1rem;
    background-color: #00a020;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.2s ease;
    white-space: nowrap;
  }
  
  .button-confirm:hover {
    background-color: #03ba00;
  }

  .button-cancel {
    padding: 0.5rem 1rem;
    font-size: 1rem;
    background-color: #a00000;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.2s ease;
    white-space: nowrap;
  }
  
  .button-cancel:hover {
    background-color: #ba0000;
  }
</style>
  