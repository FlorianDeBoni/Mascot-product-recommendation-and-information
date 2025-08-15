<!-- The side menu component -->

<template>
    <div>
      <!-- Toggle button -->
      <div style="position: fixed; top: 1%; right: 0.5%; z-index: 10001;">
        <BurgerButtonReverse ref="burger_button_reverse" @move_bar_reverse="toggle_menu_reverse"></BurgerButtonReverse>
      </div>
      <div id="menu_reverse" style="height: 100%;" :class="{ open: is_menu_open_reverse, close: !is_menu_open_reverse }">
        <div :class="{ open: is_menu_open_reverse, close: !is_menu_open_reverse }"
          style="position: fixed; top: 0.5px; right: 0; width: 32vw; height: 8%; background-color: white; z-index: 10000; text-align: center; margin-left: -20px; transition: right 0.5s ease-in-out;">
        </div>
        <div style="height: 8%;">
        </div>
        <div style="text-align: center;">
          <NavigationElement text="Home" :selected="false" :redirect="home_url"></NavigationElement>
          <NavigationElement text="ID based queries" :selected="true" :redirect="information_url"></NavigationElement>
          <NavigationElement text="recommendation queries" :selected="false" :redirect="recommendation_url"></NavigationElement>
        </div>
        <LightBulbButton
            style="position:absolute; scale:1.3; bottom: 15vh; right: 5vw; z-index: 999;" @click="change_to_feedback">
        </LightBulbButton>
      </div>
    </div>
  </template>
  
<script>
  import BurgerButtonReverse from '../shared/BurgerButtonReverse.vue';
  import LightBulbButton from '../shared/LightBulbButton.vue';
  import NavigationElement from '../shared/NavigationElement.vue';
 
  export default {
    emits: ["toggle_menu_reverse", "open_feedback"],
    components: {
      BurgerButtonReverse,
      LightBulbButton,
      NavigationElement,
    },
    data() {
      return {
        is_menu_open_reverse: false,
        feedback_tab: false,
        recommendation_url: process.env.VUE_APP_RECOMMENDATION_URL,
        home_url: process.env.VUE_APP_HOME_URL,
        information_url: process.env.VUE_APP_INFORMATION_URL,
      };
    },
    methods: {
      toggle_menu_reverse(checked) {
        // Open/close the menu
        this.is_menu_open_reverse = checked;
        this.$emit("toggle_menu_reverse", checked);
      },
      change_to_feedback() {
        this.feedback_tab = true;
        this.$emit("open_feedback");
      },
    },
  };
  </script>
  
  <style scoped>
  .open {
    right: 0 !important;
  }
  
  .close {
    right: -45vw !important;
  }
  
  ::-webkit-scrollbar {
    width: 12px;
  }
  
  ::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 6px;
  }
  
  ::-webkit-scrollbar-thumb {
    background: linear-gradient(45deg, #4158D0, #C850C0);
    border-radius: 6px;
  }
  
  ::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(45deg, #FFCC70, #C850C0);
  }
  
  @keyframes fade_in {
    from {
      opacity: 0;
    }
  
    to {
      opacity: 1;
    }
  }

  div {
    scroll-behavior: smooth;
  }
  
  #menu_reverse {
    position: fixed;
    top: 0px;
    right: -32vw;
    width: 30vw;
    height: 95vh;
    font-family: Arial, sans-serif;
    overflow-y: auto;
    overflow-x: hidden;
    border: 1px solid #ddd;
    padding: 20px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    background-color: white;
    transition: right 0.5s ease-in-out;
    z-index: 1;
  }
  </style>
  