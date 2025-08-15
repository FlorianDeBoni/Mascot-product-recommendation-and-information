<template>
    <transition name="fade-slide">
      <div v-if="visible" class="alert">
        <div class="alert-text">
          <strong>⚠️ Warning!</strong> <span v-html="message"></span>
        </div>
        <div class="closebtn" @click="hide">&times;</div>
      </div>
    </transition>
  </template>
  
  
  <script>
  export default {
    name: 'AlertBanner',
    data() {
      return {
        visible: false,
        message: 'Your text here.'
      };
    },
    methods: {
      show(message) {
        this.message = message;
        this.visible = true;
      },
      hide() {
        this.visible = false;
      }
    },
  };
  </script>
  
  <style scoped>
  .alert {
    position: fixed;
    top: 0;
    left: 12.5%;
    width: 75%;
    z-index: 9999;
    padding: 20px;
    background-color: #ffd86c;
    color: black;
    display: flex;
    align-items: center;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    text-align: center;
  }
  
  .alert-text {
    flex: 0.98;
    text-align: left;
  }
  
  .closebtn {
    position: absolute;
    right: 1.5%;
    font-weight: bold;
    font-size: 40px;
    cursor: pointer;
    transition: color 0.3s ease;
  }
  
  .closebtn:hover {
    color: white;
  }
  
  .fade-slide-enter-active,
  .fade-slide-leave-active {
    transition: opacity 0.5s ease, transform 0.5s ease;
  }
  .fade-slide-enter-from,
  .fade-slide-leave-to {
    opacity: 0;
    transform: translateY(-100%);
  }
  
  </style>
  