<!-- The top left corner button to display the sidebar menu -->

<template>
    <div style="position: absolute; right:0; display: flex; align-items: center; gap: 10px;">
      <label for="checkbox_reverse" class="toggle-label">Navigation</label>
      <input type="checkbox" id="checkbox_reverse" v-model="checked_reverse" />
      <label for="checkbox_reverse" class="toggle">
        <div class="bars" id="bar1"></div>
        <div class="bars" id="bar2"></div>
        <div class="bars" id="bar3"></div>
      </label>
    </div>
  </template>
    
  <script>
    export default {
      emits: ["move_bar_reverse"],
      data() {
        return {
          checked_reverse: false, // This controls the checkbox state for the side menu
        };
      },
      watch: {
        checked_reverse(new_val) {
          // To track if the button change its state
          this.handle_checked_change_reverse(new_val);
        },
        $route() {
          this.checked = false;
        },
      },
      methods: {
        handle_checked_change_reverse(new_val) {
          // To emit a message to move the sidebar menu
          this.$emit("move_bar_reverse", new_val);
        },
      },
    };
  </script>
    
  <style scoped>
    #checkbox_reverse {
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
    
    #checkbox_reverse:checked + .toggle .bars {
      position: absolute;
      transition-duration: 0.5s;
    }
    
    #checkbox_reverse:checked + .toggle #bar2 {
      transform: scaleX(0);
      transition-duration: 0.5s;
    }
    
    #checkbox_reverse:checked + .toggle #bar1 {
      width: 100%;
      transform: rotate(45deg);
      transition-duration: 0.5s;
    }
    
    #checkbox_reverse:checked + .toggle #bar3 {
      width: 100%;
      transform: rotate(-45deg);
      transition-duration: 0.5s;
    }
    
    #checkbox_reverse:checked + .toggle {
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
    