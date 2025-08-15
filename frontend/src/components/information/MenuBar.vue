<!-- The side menu component -->

<template>
    <div>
      <!-- Toggle button -->
      <div style="position: fixed; top: 1%; left: 0.5%; z-index: 10001;">
        <BurgerButton ref="burger_button" @move_bar="toggle_menu"></BurgerButton>
      </div>
      <div id="menu" style="height: 100%;" :class="{ open: is_menu_open, close: !is_menu_open }">

        <div :class="{ open: is_menu_open, close: !is_menu_open }"
          style="position: fixed; top: 0.5px; left: 0; width: 32vw; height: 8%; background-color: white; z-index: 10000; text-align: center; margin-left: -20px; transition: left 0.5s ease-in-out;">
        </div>
        <div style="height: 8%;">
        </div>
        <div style="text-align: center;">
          <DeleteButton style="z-index: 10;" @restart="restart"></DeleteButton>
          <div style="height: 3vh;"></div>
          <TrustSlider class="trust-slider" @value="change_trust"></TrustSlider>
          <div style="height: 3vh;"></div>
          <h2>Prompts:</h2>
          <div style="height: 100%; width: 100%;">
            <div v-for="(prompt_setting, index) in prompt_settings" :key="index" style="position: relative;" :style="{ zIndex: 10 - index }">
              <SinglePrompt 
                :ref="'prompt '+index"
                :title="prompt_setting.title"
                :help_text="prompt_setting.help_text"
                dir="information"
                :prompt_name="prompt_setting.prompt_name"
                :tool="prompt_setting.tool"
                :sub_tool="prompt_setting.sub_tool"
                position_arrow="14%"
                position_text="250%"
                :z_index="10 - index"
                >
              </SinglePrompt>
            </div>
          </div>
          <div style="height: 80px;"></div>
        </div>
      </div>
    </div>
  </template>
  
<script>
  import BurgerButton from '../shared/BurgerButton.vue';
  import DeleteButton from './DeleteButton.vue';
  import TrustSlider from './TrustSlider.vue';
  import SinglePrompt from '../shared/SinglePrompt.vue';

  export default {
    emits: ["toggle_menu", "restart", "change_trust"],
    components: {
      BurgerButton,
      DeleteButton,
      TrustSlider,
      SinglePrompt,
    },
    data() {
      return {
        is_menu_open: false,
        is_loading: false,
        prompt_settings: [],
      };
    },
    async mounted() {
      this.prompt_settings = [
          {
            title: "Extracting ID", 
            help_text: "This section is made to make you edit the prompt used to extract the product ID from the query input. Note that if no ID is found, the chatbot will block and be inefficient.",
            prompt_name: "id_extraction",
            tool: "information",
            sub_tool: "extractingID",
          },
          {
            title: "Identifying recommendation", 
            help_text: "This section is made to make you edit the prompt used to determine if the query is actually a rcommendation. If the query is detected as a recommendation, the user will be advive to use the other interface.",
            prompt_name: "is_recommendation",
            tool: "information",
            sub_tool: "rerouting",
          },
          {
            title:"Generating answer",
            help_text:"This section is made to make you edit the prompt used to answer the question once the product is extracted from the database (the json).",
            prompt_name: "answer_request",
            tool: "null",
            sub_tool: "null",
          },
          {
            title:"Generic answer",
            help_text:"This section is made to make you edit the prompt used to generate a generic answer when the user entered an input which is not containing a product ID and is not a recommendation query neither.",
            prompt_name: "misuse_answer",
            tool: "null",
            sub_tool: "null",
          },
        ]
    },
    methods: {
      toggle_menu(checked) {
        // Open/close the menu
        this.is_menu_open = checked;
        this.$emit("toggle_menu", checked);
      },
      restart() {
        this.$emit("restart");
      },
      change_trust(level) {
        this.$emit("change_trust", level);
      },
    },
  };
  </script>
  
  <style scoped>
  .open {
    left: 0 !important;
  }
  
  .close {
    left: -45vw !important;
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
  
  div {
    scroll-behavior: smooth;
  }
  
  details {
    border: 1px solid #ddd;
    background-color: #fff;
  }
  
  details summary {
    padding: 0.75em 1em;
    cursor: pointer;
    font-size: 1.2em;
    text-align: center;
    margin: 0;
    background-color: #f9f9f9;
    border-radius: 6px 6px 0 0;
    border-bottom: 1px solid #ddd;
    list-style: none;
    outline: none;
    position: relative;
    transition: background-color 0.2s ease-in-out;
  }
  
  details summary:hover {
    background-color: #ececec;
  }
  
  details summary::-webkit-details-marker {
    display: none;
  }
  
  details summary::after {
    content: '▼';
    position: absolute;
    right: 1em;
    top: 50%;
    transform: translateY(-50%);
    font-size: 1.3em;
    font-weight: bold;
    color: #333;
  }
  
  details[open] summary::after {
    content: '▲';
    position: absolute;
    right: 1em;
    top: 50%;
    transform: translateY(-50%);
    font-size: 1.3em;
  }
  
  .details-content {
    animation: fade_in 0.3s ease-in-out;
  }
  
  @keyframes fade_in {
    from {
      opacity: 0;
    }
  
    to {
      opacity: 1;
    }
  }
  
  #menu {
    position: fixed;
    top: 0px;
    left: -32vw;
    width: 30vw;
    height: 95vh;
    font-family: Arial, sans-serif;
    overflow-y: auto;
    overflow-x: hidden;
    border: 1px solid #ddd;
    padding: 20px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    background-color: white;
    transition: left 0.5s ease-in-out;
    z-index: 1;
  }
  </style>
  