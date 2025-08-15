<!-- The main component with all the areas -->

<template>
  <WarningBanner ref="warning_banner" style="z-index: 1000000001;"></WarningBanner>
  <div v-if="this.loading || this.menu_loading"
    style="position: fixed; top:0%; z-index: 1000000000; pointer-events: auto;">
    <LoaderVue style="pointer-events: none;" :message="loading_message"></LoaderVue>
  </div>
  <div class="main-content">
    <MenuBar style="z-index: 1;" ref="Menu" @toggle_menu="toggle_menu" @new_email="new_email" @message="update_message"
      @loading="update_loading" :generating="generating"></MenuBar>
    <MenuBarReverse ref="menu_reverse" style="z-index: 1;" @toggle_menu_reverse="toggle_menu_reverse" @open_feedback="open_feedback"></MenuBarReverse>
    <div v-show="!feedback_tab" :class="{ 'open-message': is_menu_open, 'close-message': !is_menu_open && !is_menu_open_reverse, 'open-message-reverse': is_menu_open_reverse, 'close-message-reverse': !is_menu_open_reverse }"
      style="position: relative; display: flex; flex-direction: column; margin: 10px; align-items: center; transition: left 0.5s ease-in-out;">
      <h1>Recommendation Query Analyzer</h1>
      <MessageBox ref="message" @message_sent="generate_products" :is_menu_open="is_menu_open" :is_loading="false"></MessageBox>
      <div style="width: 50vw;">
        <PromptArea ref="prompt"></PromptArea>
        <SinglePrompt ref="identify request"
        title="Identify request type prompt"
        help_text="This section is made to make you edit the prompt used to identify the request type and eventually generating a rerouting message shown in the 'Warning banner'."
        dir="recommendation"
        prompt_name="is_information_request"
        tool="recommendation"
        sub_tool="rerouting"
        position_arrow="50%"
        position_text="50%"
        :z_index="10"
        >
        </SinglePrompt>
        <SinglePrompt ref="translation"
        title="Translation prompt"
        help_text="This section is made to make you edit the prompt used to eventually translate the user input from danish to english."
        dir="recommendation"
        prompt_name="translation"
        tool="null"
        sub_tool="null"
        position_arrow="50%"
        position_text="50%"
        :z_index="9">
        </SinglePrompt>
        <SinglePrompt ref="context_filter"
        title="Context filter prompt"
        help_text="This section is made to make you edit the prompt used to filter the attributes matched with the entries in the database using the context of the user's input. Note that {message} is replaced by user's input, {attribute_name} by the actual considered attribute name and {keywords_string} by the the database entries that have been matched."
        dir="recommendation"
        prompt_name="filter_in_context"
        tool="recommendation"
        sub_tool="Filter"
        position_arrow="50%"
        position_text="50%"
        :z_index="8">
        </SinglePrompt>
        <SinglePrompt ref="email_prompt"
        title="Email generation prompt"
        help_text="This section is made to make you edit the prompt used to generate the final email output. it is composed of a header with the data computed so far and an editable part for the format."
        dir="recommendation"
        prompt_name="answer_request"
        tool="null"
        sub_tool="null"
        position_arrow="50%"
        position_text="50%"
        :z_index="7">
        </SinglePrompt>
      </div>
      <div style="text-align: center;" :class="{ 'open-message': is_menu_open, 'close-message': !is_menu_open }"
        v-show="email_output !== null">
        <h1>Generated email</h1>
        <EmailOutputBox :text="formatted_email_output" @clear="clear_email"></EmailOutputBox>
      </div>
    </div>
  </div>
  <div v-show="feedback_tab"
    style="position:absolute; width: 100vw; height: 100vh; display: flex; align-items: center; justify-content: center; transition: left 0.5s ease-in-out;"
    :class="{ 'open-message': is_menu_open, 'close-message': !is_menu_open && !is_menu_open_reverse, 'open-message-reverse': is_menu_open_reverse, 'close-message-reverse': !is_menu_open_reverse }">
    <FeedbackVue @submitted="submit_feedback" @back_to_app="back_to_app" text="This section will send to our teams the input you wrote as well as the different results in the side menu, your rating and the comment. Those elements are useful for us to replicate the comportment you encountered to better understand it."></FeedbackVue>
  </div>
  <div style="position: fixed; bottom: 0%; right: 15px;">Last Update: 02/08/2025</div>
</template>


<script>
import MenuBar from './MenuBar.vue';
import MenuBarReverse from './MenuBarReverse.vue';
import MessageBox from './MessageBox.vue';
import LoaderVue from './LoaderVue.vue';
import EmailOutputBox from './EmailOutputBox.vue';
import PromptArea from './PromptArea.vue';
import SinglePrompt from '../shared/SinglePrompt.vue';
import FeedbackVue from '../shared/FeedbackVue.vue';
import WarningBanner from '../shared/WarningBanner.vue';
import axios from 'axios';

export default {
  components: {
    MenuBar,
    MessageBox,
    LoaderVue,
    EmailOutputBox,
    PromptArea,
    SinglePrompt,
    FeedbackVue,
    MenuBarReverse,
    WarningBanner,
  },
  data() {
    return {
      feedback_tab: false,
      loading: false,
      is_menu_open: false,
      is_menu_open_reverse: false,
      email_output: null,
      email_input: '',
      menu_loading: false,
      generating: false,
      cancel: false,
      loading_message: "Extracting attributes from the query",
    };
  },
  async mounted() {
    axios.defaults.withCredentials = true;
    await axios.get(`${process.env.VUE_APP_BACKEND_URL}/csrf`)
    .then((response) => {
        axios.interceptors.request.use((config) => {
            const csrfToken = response.data.csrfToken;
            config.headers['X-CSRFToken'] = csrfToken;
            return config;
        });
    }).catch((error) => {
        console.error("Error fetching CSRF token:", error);
    });
  },
  computed: {
    formatted_email_output() {
      // Convert gpt response into html
      if (!this.email_output) return '';
      let formatted = this.email_output.replace(/\n/g, '<br>');
      formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
      formatted = formatted.replace(/\*(.*?)\*/g, '<em>$1</em>');
      formatted = formatted.replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, '<a href="$2" target="_blank">$2</a>');
      return formatted;
    }
  },
  methods: {
    back_to_app() {
      // To handle the back to app message from feedback area
      this.feedback_tab = false;
    },
    submit_feedback(note, comment) {
      // To handle the submit feedback message from feedback area
      this.feedback_tab = false;
      const now = new Date();
      const readable_date_time = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()} ` +
        `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}`;
      const values = [
          [
            now.getTime(),
            readable_date_time,
            this.email_input,
            this.$refs.message.$refs.language.is_danish_input().toString(),
            this.$refs.prompt.prompts[4],
            this.$refs.prompt.prompts[2],
            this.$refs.prompt.prompts[0],
            this.$refs.prompt.prompts[3],
            this.$refs.prompt.prompts[1],
            this.$refs.prompt.prompts[5],
            this.$refs.prompt.prompts[6],
            this.$refs.prompt.prompts[7],
            this.$refs.prompt.prompts[8],
            this.$refs.Menu.$refs["Keywords Features"].items,
            this.$refs.Menu.$refs["Keywords Available colors"].items,
            this.$refs.Menu.$refs["Keywords Product type"].items,
            this.$refs.Menu.$refs["Keywords Certification"].items,
            this.$refs.Menu.$refs["Keywords Product range"].items,
            this.$refs.Menu.$refs["Keywords Industry name"].items,
            this.$refs.Menu.$refs["Keywords Customer segment"].items,
            this.$refs.Menu.$refs["Keywords Materials"].items,
            this.$refs.Menu.$refs["Keywords Quality number"].items,
            [...this.$refs.Menu.$refs.features.exact_items, ...this.$refs.Menu.$refs.features.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.available_colors.exact_items, ...this.$refs.Menu.$refs.available_colors.semantic_items].map(item => { return { value: item.value, similarity: item.value } }),
            [...this.$refs.Menu.$refs.product_type.exact_items, ...this.$refs.Menu.$refs.product_type.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.certification.exact_items, ...this.$refs.Menu.$refs.certification.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.product_range.exact_items, ...this.$refs.Menu.$refs.product_range.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.industry_name.exact_items, ...this.$refs.Menu.$refs.industry_name.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.customer_segment.exact_items, ...this.$refs.Menu.$refs.customer_segment.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.materials.exact_items, ...this.$refs.Menu.$refs.materials.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.quality_number.exact_items, ...this.$refs.Menu.$refs.quality_number.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            this.$refs.Menu.$refs.product.products.map(item => { return { description: item.description, ID: item.id } }),
            this.email_output || "",
            note + "/5",
            comment
          ]
        ];
      const form_data = new URLSearchParams();
      form_data.append("sheetID", process.env.VUE_APP_SHEET_ID);
      form_data.append("range", "Feedback");
      form_data.append("values", JSON.stringify(values));
      axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/sheet`, form_data, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
    },
    open_feedback() {
      // To open the feedback tab
      this.feedback_tab = true;
    },
    clear_email() {
      // Clear the email output area
      this.cancel = true;
      this.email_output = null;
    },
    update_message(message) {
      // Update the message written in loadinng screen
      this.loading_message = message;
    },
    update_loading(state) {
      // To handle the loading message received from the menu area
      this.menu_loading = state;
    },
    async new_email() {
      // To generate an output message
      if (!this.loading && !this.generating && !this.menu_loading && !this.cancel) {
        this.email_input = this.$refs.message.message;
        this.loading_message = "Setting up the prompt";
        const products = this.$refs.Menu.$refs.product.products.filter(obj => obj.checked);
        const email_prompt = this.$refs.email_prompt.prompt;
        if (products.length <= 0) {
          alert("Please generate and select some products first");
        }
        else if (email_prompt.trim() == '') {
          alert("Please enter a prompt for email generation");
        }
        else {
          this.loading = true;
          await this.streamOpenAI(products, this.email_input, email_prompt);
        }
      }
      else {
        this.loading = true;
        this.cancel = true;
        while (this.cancel) {
          await new Promise(resolve => setTimeout(resolve, 100));
        }
        this.loading = false;
        this.new_email();
      }
    },
    toggle_menu(checked) {
      // Open/Close the side menu
      this.is_menu_open = checked;
      if (this.is_menu_open_reverse && checked) this.$refs.menu_reverse.$refs.burger_button_reverse.checked_reverse = false;
    },
    async generate_products(message) {
      // The script executed when the request query is sent
      if (!this.loading) {
        this.loading = true;
        let form_data = new URLSearchParams();
        form_data.append("message", message);
        let prompt = this.$refs["identify request"].prompt;
        if (prompt.trim() == "") prompt = '';
        form_data.append("prompt", prompt);
        const structures = this.$refs["identify request"].$refs.structure.fields.map(field => {
          const trimmed = field.value.trim();
          return trimmed == '' ? '' : field.value;
        });
        form_data.append("structures", JSON.stringify(structures));
        const rerouting_response = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/identify_id_based_query`, form_data, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
        if (rerouting_response.data.request_type != 'recommendation') {
          this.$refs.warning_banner.show(rerouting_response.data.rerouting_message);
        }
        // Translation step (optional)
        let translation = message;
        if (this.$refs.message.$refs.language.is_danish_input()) {
          this.loading_message = "Translating the query in english";
          const form_data = new URLSearchParams();
          form_data.append("message", message);
          let prompt = this.$refs.translation.prompt;
          if (prompt.trim()=='') prompt = "";
          form_data.append("prompt", prompt);
          const translation_response = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/translate`, form_data, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
          translation = translation_response.data.translation;
        }
        // Initializing variables
        this.loading_message = "Extracting attributes from the query";
        this.loading = true;
        this.email_input = translation;
        let response1;
        const attribute_names = this.$refs.prompt.attributes;
        const prompts = this.$refs.prompt.prompts;
        let exact_attributes = {};
        let semantic_attributes = {};
        this.loading_message = `Extracting attributes`;
        let payload_prompts = {};
        let payload_structures = {};
        for (let i = 0; i < attribute_names.length; i++) {
          // Iterating on attribute types
          let prompt;
          if (prompts[i].trim() != '') {
            prompt = prompts[i];
          }
          else {
            prompt = '';
          }
          payload_prompts[attribute_names[i]] = prompt;

          let structure = this.$refs.prompt.$refs[`structure${attribute_names[i]}`][0].fields[0]['value'];
          if (structure.trim() == '') {
            structure = '';
          }
          payload_structures[attribute_names[i]] = structure;
        }

        // Sending the request to the backend
        form_data = new URLSearchParams();
        form_data.append("message", translation);
        form_data.append("prompts", JSON.stringify(payload_prompts));
        form_data.append("structures", JSON.stringify(payload_structures));
        form_data.append("max", 5);
        response1 = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/extract_attributes_from_email`, form_data, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});

        const keywords = response1.data.keywords;
        const exact_attributes_per_type = response1.data.exact;
        const semantic_attributes_per_type = response1.data.semantic;

        for (let i = 0; i < attribute_names.length; i++) {
          this.$refs.Menu.$refs[`Keywords ${attribute_names[i]}`].items = keywords[attribute_names[i]] || [];
          exact_attributes[attribute_names[i]] = exact_attributes_per_type[attribute_names[i]];
          semantic_attributes[attribute_names[i]] = semantic_attributes_per_type[attribute_names[i]];
        }

        this.loading_message = "Finding matching products";
        // Notifying the menu areas to be updated and generate products
        await this.$refs.Menu.update_step1(exact_attributes_per_type, semantic_attributes_per_type);
        // Adding a log to the log sheet
        const products = this.$refs.Menu.$refs.product.products;
        this.$refs.Menu.$refs.burger_button.checked = true;
        this.$refs.Menu.is_menu_open = true;
        this.is_menu_open = true;
        const range = "Whole Pipeline";
        const now = new Date();
        const readable_date_time = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()} ` +
          `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}`;
        const values = [
            [now.getTime(),
              readable_date_time,
            this.email_input,
            this.$refs.message.$refs.language.is_danish_input().toString(),
            prompts[0],
            prompts[1],
            prompts[2],
            prompts[3],
            prompts[4],
            prompts[5],
            prompts[6],
            prompts[7],
            prompts[8],
            this.$refs.Menu.$refs["Keywords Features"].items,
            this.$refs.Menu.$refs["Keywords Available colors"].items,
            this.$refs.Menu.$refs["Keywords Product type"].items,
            this.$refs.Menu.$refs["Keywords Certification"].items,
            this.$refs.Menu.$refs["Keywords Product range"].items,
            this.$refs.Menu.$refs["Keywords Industry name"].items,
            this.$refs.Menu.$refs["Keywords Customer segment"].items,
            this.$refs.Menu.$refs["Keywords Materials"].items,
            this.$refs.Menu.$refs["Keywords Quality number"].items,
            [...this.$refs.Menu.$refs.features.exact_items, ...this.$refs.Menu.$refs.features.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.available_colors.exact_items, ...this.$refs.Menu.$refs.available_colors.semantic_items].map(item => { return { value: item.value, similarity: item.value } }),
            [...this.$refs.Menu.$refs.product_type.exact_items, ...this.$refs.Menu.$refs.product_type.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.certification.exact_items, ...this.$refs.Menu.$refs.certification.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.product_range.exact_items, ...this.$refs.Menu.$refs.product_range.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.industry_name.exact_items, ...this.$refs.Menu.$refs.industry_name.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.customer_segment.exact_items, ...this.$refs.Menu.$refs.customer_segment.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.materials.exact_items, ...this.$refs.Menu.$refs.materials.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            [...this.$refs.Menu.$refs.quality_number.exact_items, ...this.$refs.Menu.$refs.quality_number.semantic_items].map(item => { return { value: item.value, similarity: item.similarity } }),
            products.map(item => { return { description: item.description, ID: item.id } })]];
        form_data = new URLSearchParams();
        form_data.append("sheetID", process.env.VUE_APP_SHEET_ID); 
        form_data.append("range", range);
        form_data.append("values", JSON.stringify(values));
        this.loading = false;
        axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/sheet`, form_data, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
      }
    },
    async streamOpenAI(products, email, prompt) {
      // To stream openai answer in the email output area
      const formData = new URLSearchParams();
      formData.append("products", JSON.stringify(products));
      formData.append("email", email);
      formData.append("prompt", prompt);
      const csrfToken = this.getCookie('csrftoken');
      const response = await fetch(`${process.env.VUE_APP_BACKEND_URL}/recommendation/generate_email`, {
                                          method: "POST",
                                          body: formData,
                                          headers: {
                                              'Content-Type': 'application/x-www-form-urlencoded',
                                              'X-CSRFToken': csrfToken,
                                          },
                                          credentials: "include",
                                        });
      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      this.email_output = "";
      this.loading = false;
      let done;
      this.generating = true;
      while (!done) {
          const { done, value } = await reader.read();
          if (done || this.cancel) break;
          this.email_output += decoder.decode(value);
      }
      this.cancel = false;
      this.generating = false;
      const now = new Date();
      const readableDateTime = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()} ` +
        `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}`;
      const values = [
          [now.getTime(),
          readableDateTime,
          this.email_input,
          this.$refs.Menu.$refs.product.products.filter(obj => obj.checked).map(item => { return { description: item.description, ID: item.id } }),
          prompt,
          this.email_output || "Canceled"]];
      const form_data = new URLSearchParams();
      form_data.append("sheetID", process.env.VUE_APP_SHEET_ID);
      form_data.append("range", "Email Request");
      form_data.append("values", JSON.stringify(values));
      axios.post(`${process.env.VUE_APP_BACKEND_URL}/recommendation/sheet`, form_data, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
    },
    toggle_menu_reverse(checked) {
      this.is_menu_open_reverse = checked;
      if (this.is_menu_open && checked) this.$refs.Menu.$refs.burger_button.checked = false;
    },
    getCookie(name) {
      const cookies = document.cookie.split(';');
      for (let cookie of cookies) {
          cookie = cookie.trim();
          if (cookie.startsWith(name + '=')) {
              return decodeURIComponent(cookie.substring(name.length + 1));
          }
      }
      return null;
  },
  },
};
</script>

<style scoped>
.close-message {
  left: 0;
}

.open-message {
  left: 12vw;
}

.open-message-reverse {
  left: -12vw;
}

.email-output-box {
  text-align: justify;
  width: 50vw;
  height: 37vh;
  overflow-y: auto;
  padding: 20px;
  margin: 10px auto;
  border: 1px solid #ccc;
  border-radius: 8px;
  background-color: #2d2d2d;
  color: white;
  font-family: Arial, sans-serif;
  line-height: 1.6;
  word-wrap: break-word;
  white-space: pre-wrap;
}

.email-output-box::-webkit-scrollbar {
  width: 6px;
}

.email-output-box::-webkit-scrollbar-track {
  background: #3c3c3c;
  border-radius: 3px;
}

.email-output-box::-webkit-scrollbar-thumb {
  background: #666;
  border-radius: 3px;
}

.email-output-box::-webkit-scrollbar-thumb:hover {
  background: #888;
}

.email-output-box:disabled {
  background-color: #3c3c3c;
  color: #999;
}

.main-content {
  z-index: 10;
  height: 100vh;
  width: 100vw;
  position: fixed;
  overflow-y: auto;
  overflow-x: hidden;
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
</style>
