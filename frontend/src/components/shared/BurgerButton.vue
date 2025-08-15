<!-- The top left corner button to display the sidebar menu -->

<template>
    <div style="display: flex; align-items: center; gap: 10px;">
      <input type="checkbox" id="checkbox-burger" v-model="checked" />
      <label for="checkbox-burger" class="toggle">
        <div class="bars" id="bar1"></div>
        <div class="bars" id="bar2"></div>
        <div class="bars" id="bar3"></div>
      </label>
      <label for="checkbox-burger" class="toggle-label">Options</label>
    </div>
  </template>
    
  <script>
    export default {
      emits: ["move_bar"],
      data() {
        return {
          checked: false, // This controls the checkbox state for the side menu
        };
      },
      watch: {
        checked(new_val) {
          // To track if the button change its state
          this.handle_checked_change(new_val);
        },
        $route() {
          this.checked = false;
        },
      },
      methods: {
        handle_checked_change(new_val) {
          // To emit a message to move the sidebar menu
          this.$emit("move_bar", new_val);
        },
      },
    };
  </script>
    
  <style scoped>
    #checkbox-burger {
      display: none;
    }
    
    .toggle {
      position: relative;
      width: 40px;
      height: 40px;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 10px;
      transition-duration: 0.5s;
    }
    
    .bars {
      width: 100%;
      height: 4px;
      background-color: rgb(176, 92, 255);
      border-radius: 4px;
    }
    
    #bar2 {
      transition-duration: 0.8s;
    }
    
    #bar1,
    #bar3 {
      width: 70%;
    }
    
    #checkbox-burger:checked + .toggle .bars {
      position: absolute;
      transition-duration: 0.5s;
    }
    
    #checkbox-burger:checked + .toggle #bar2 {
      transform: scaleX(0);
      transition-duration: 0.5s;
    }
    
    #checkbox-burger:checked + .toggle #bar1 {
      width: 100%;
      transform: rotate(45deg);
      transition-duration: 0.5s;
    }
    
    #checkbox-burger:checked + .toggle #bar3 {
      width: 100%;
      transform: rotate(-45deg);
      transition-duration: 0.5s;
    }
    
    #checkbox-burger:checked + .toggle {
      transition-duration: 0.5s;
      transform: rotate(180deg);
    }
    
    .toggle-label {
      font-size: 16px;
      font-weight: bold;
      color: #333;
      cursor: pointer;
    }
  </style>
    