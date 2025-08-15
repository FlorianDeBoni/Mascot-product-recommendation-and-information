<template>
    <WarningBanner ref="warning_banner"></WarningBanner>
    <MenuBar ref="menu" style="z-index: 1;" @toggle_menu="toggle_menu" @restart="restart" @change_trust="change_trust"></MenuBar>
    <MenuBarReverse ref="menu_reverse" style="z-index: 1;" @toggle_menu_reverse="toggle_menu_reverse" @open_feedback="open_feedback"></MenuBarReverse>
    
    <div v-show="!feedback_tab" class="wrapper" :class="{ 'open-message': is_menu_open, 'close-message': !is_menu_open && !is_menu_open_reverse, 'open-message-reverse': is_menu_open_reverse, 'close-message-reverse': !is_menu_open_reverse }">
        <div class="history" ref="history">
            <div v-for="(message, index) in history" :key="index" :class="message.role">
                <div v-show="message.role != 'system'" class="message-bubble" v-html="convert_gpt_text(message.content)">
                </div>
            </div>
            <div v-show="waiting_yes_or_no_id || waiting_yes_or_no_recommendation || waiting_yes_or_no_web_search || waiting_yes_or_no_web_search_generic">
                <YesNoButtons @clicked="yes_no_clicked"></YesNoButtons>
            </div>
    
            <div v-show="waiting_for_id">
                <IDField ref="ID_field" @ID_submit="submit_ID" @ID_cancel="cancel_ID"></IDField>
            </div>
            <div v-show="loading" style="align-self: flex-start; display: flex; padding: 10px;">
                <LoadingDots></LoadingDots>
            </div>
        </div>
        <div class="foot">
            <ChatbotMessageBox @message-sent="message_sent" ref="messagebox"></ChatbotMessageBox>
        </div>
    </div>
    <div v-show="feedback_tab" style="position:absolute; width: 100vw; height: 100vh; display: flex; align-items: center; justify-content: center; transition: left 0.5s ease-in-out;" :class="{ 'open-message': is_menu_open, 'close-message': !is_menu_open && !is_menu_open_reverse, 'open-message-reverse': is_menu_open_reverse, 'close-message-reverse': !is_menu_open_reverse }">
        <FeedbackVue @submitted="submit_feedback" @back_to_app="back_to_app" text="This section will send to our teams the eventual input you wrote as well as the eventual result you may have got from the chatbot, your rating and the comment. Those elements are useful for us to replicate the comportment you encountered to better understand it."></FeedbackVue>
    </div>
    <div style="position: fixed; bottom: 0%; right: 15px;">
        Last Update: 02/08/2025
    </div>
</template>

<script>
    import { marked } from "marked";
    import { v4 as uuidv4 } from 'uuid';
    import axios from 'axios';
    import ChatbotMessageBox from './ChatbotMessageBox.vue';
    import LoadingDots from './LoadingDots.vue';
    import IDField from './IDFieldVue.vue';
    import YesNoButtons from './YesNoButtons.vue';
    import WarningBanner from '../shared/WarningBanner.vue';
    import FeedbackVue from '../shared/FeedbackVue.vue';
    import MenuBar from './MenuBar.vue';
    import MenuBarReverse from "./MenuBarReverse.vue";
    
    export default {
        components: {
            ChatbotMessageBox,
            LoadingDots,
            YesNoButtons,
            IDField,
            WarningBanner,
            FeedbackVue,
            MenuBar,
            MenuBarReverse,
        },
        data() {
            return {
                history: [{'role':'system', 'content':''}],
                loading:false,
                stop_requested:false,
                sessionId: null,
                threadId: null,
                trust_level: 1,
                waiting_yes_or_no_id: false,
                waiting_yes_or_no_recommendation: false,
                waiting_for_id: false,
                waiting_yes_or_no_web_search: false,
                waiting_yes_or_no_web_search_generic: false,
                feedback_tab: false,
                is_menu_open: false,
                is_menu_open_reverse: false,
                last_products: [],
                current_index: 0,
                extracted_ids: [],
            }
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
            const session = localStorage.getItem("sessionID");
            const thread = localStorage.getItem("threadID");
            if (session != null && thread != null) {
                const formData = new URLSearchParams();
                formData.append("sheetID", process.env.VUE_APP_SHEET_ID);
                formData.append("range", "Chatbot");
                formData.append("threadID", thread);
                formData.append("sessionID", session);
                const response = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/information/getHistory`, formData, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
                this.history = [{"role":"system", "content":""}, ...response.data["history"]];
            }         
        },
        methods: {
            end_conversation() {
                this.waiting_yes_or_no_id = false;
                this.waiting_yes_or_no_recommendation = false;
                this.waiting_yes_or_no_web_search = false;
                this.waiting_yes_or_no_web_search_generic = false;
                this.waiting_for_id = false;
                this.loading = false;
                this.$refs.messagebox.message = "";
                this.$nextTick(() => {this.$refs.messagebox.autoResize()});
                this.scroll_to_bottom();
                this.$refs.messagebox.isLoading = false;
                this.stop_requested = false;
                const index = this.history.length - 1;
                this.update_sheet(this.history[index-1]["content"], this.history[index]["content"]);
            },
            async message_sent(message) {
                if (!this.loading) {
                    this.loading = true;
                    this.history.push({"role":"user", "content":message});
                    this.scroll_to_bottom();
                    const formData = new URLSearchParams();
                    formData.append("history", JSON.stringify(this.history));
                    let base_prompt = this.$refs["menu"].$refs["prompt 0"][0].prompt;
                    if (base_prompt.trim().length == 0) base_prompt="";
                    formData.append("prompt", base_prompt);
                    let structure = this.$refs["menu"].$refs["prompt 0"][0].$refs["structure"].fields[0]["value"];
                    if (structure.trim().length == 0) structure="";
                    formData.append("structure", structure);
                    const extracted_id_response = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/information/extractID`,
                    formData,
                    {
                        withCredentials: true,
                        headers: {
                            'Content-Type': 'application/x-www-form-urlencoded'
                        }
                    });
                    if (!this.stop_requested) {
                        const ids_found = extracted_id_response.data["IDS"];
                        const answer="";
                        const index = this.history.length;
                        this.history.push({"role":"assistant", "content":answer});
                        if (ids_found && ids_found.length>0) {
                            this.last_products = [];
                            this.current_index = 0;
                            this.extracted_ids = ids_found;
                            await this.check_ids();
                        }
                        else {
                            this.extracted_ids = [];
                            this.current_index = 0;                           
                            if (this.trust_level<=1) {
                                this.history[index]["content"] += `No ID has been found in the conversation, was it intentional (this chatbot is primarly designed for product based questions)?\n`;
                                this.waiting_yes_or_no_id = true;
                                this.scroll_to_bottom();
                            }
                            else {
                                await this.check_recommendation(message);
                            }
                        }
                    }
                    else {
                        this.end_conversation();
                    }
                }
                else {
                    this.stop_requested = true;
                    if (this.waiting_yes_or_no_id || this.waiting_yes_or_no_recommendation || this.waiting_yes_or_no_web_search || this.waiting_yes_or_no_web_search_generic || this.waiting_for_id) {
                        this.end_conversation();
                    }
                }
            },
            async check_ids() {
                if (this.current_index < this.extracted_ids.length) {
                    const extracted_id = this.extracted_ids[this.current_index]; 
                    if (this.trust_level <= 1) {
                        const index = this.history.length - 1;
                        this.history[index]["content"] += `The information to the product with this ID seem to be useful to answer to your question, please verify and eventually confirm to extract the information:\n`;
                        this.$refs.ID_field.message = extracted_id;
                        this.waiting_for_id = true;
                        this.$nextTick(() => this.$refs.ID_field.$el.querySelector('input').focus());
                        this.scroll_to_bottom();
                    }
                    else {
                        await this.extract_product(extracted_id);
                    }
                }
                else await this.generate_answer();
            },
            convert_gpt_text(text) {
                return marked(text);
            },
            scroll_to_bottom() {
                this.$nextTick(() => {
                    const historyDiv = this.$refs.history;
                    if (historyDiv) {
                        historyDiv.scrollTop = historyDiv.scrollHeight;
                    }
                });
            },
            update_sheet(question, answer) {
                if (!this.sessionId) {
                    this.sessionId = localStorage.getItem("sessionID") || uuidv4();
                    localStorage.setItem("sessionID", this.sessionId);
                }
                if (!this.threadId) {
                    this.threadId = localStorage.getItem("threadID") || uuidv4();
                    localStorage.setItem("threadID", this.threadId);
                }
                const now = new Date();
                const readableDateTime = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()} ` +
                                `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}`;
                const formData = new URLSearchParams();
                formData.append("sheetID", process.env.VUE_APP_SHEET_ID);
                formData.append("range", "Chatbot");
                formData.append("sheetID", process.env.VUE_APP_SHEET_ID);
                formData.append("values", JSON.stringify([[
                        uuidv4(),
                        readableDateTime,
                        this.sessionId,
                        this.threadId,
                        question,
                        answer
                    ]]));
                axios.post(`${process.env.VUE_APP_BACKEND_URL}/information/sheet`, formData, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}})
            },
            restart() {
                if ((this.history != []) && !this.loading) {
                    this.history = [{'role':'system', 'content':''}];
                    this.threadId = uuidv4();
                    localStorage.setItem("threadID", this.threadId);
                }
            },
            change_trust(level) {
                this.trust_level = level;
            },
            yes_no_clicked(value) {
                if (this.waiting_yes_or_no_id) {
                    this.waiting_yes_or_no_id = false;
                    let message = "***\n"
                    if (value == "yes") {
                        message += "You answered yes\n***\n";
                        const index = this.history.length - 1;
                        this.history[index]["content"] += message;
                        this.scroll_to_bottom();
                        const input = this.history[index-1]["content"];
                        this.check_recommendation(input);
                    }
                    else {
                        message += "You answered no\n***\nPlease enter your product ID below:\n";
                        const index = this.history.length - 1;
                        this.history[index]["content"] += message;                        
                        this.waiting_for_id = true;
                        this.$nextTick(() => this.$refs.ID_field.$el.querySelector('input').focus());
                        this.scroll_to_bottom();
                    }
                }
                else if (this.waiting_yes_or_no_recommendation) {
                    this.waiting_yes_or_no_recommendation = false;
                    const index = this.history.length - 1;
                    if (value == "yes") {
                        this.history[index]["content"] += "***\nYou answered yes.\n***\n";
                        this.answer_recommendation();
                    }
                    else {
                        this.history[index]["content"] += "***\nYou answered no.\n***\n";
                        this.end_conversation();
                    }
                }
                else if (this.waiting_yes_or_no_web_search) {
                    this.waiting_yes_or_no_web_search = false;
                    const index = this.history.length - 1;
                    if (value == "yes") {
                        this.history[index]["content"] += "\n***\nHere is what I can answer based on my research:\n\n";
                        this.answer_web_search();
                    }
                    else {
                        this.history[index]["content"] += "***\nYou answered no.\n***\n";
                        this.end_conversation();
                    }
                }
                else if (this.waiting_yes_or_no_web_search_generic) {
                    this.waiting_yes_or_no_web_search_generic = false;
                    const index = this.history.length - 1;
                    if (value == "yes") {
                        this.history[index]["content"] += "\n***\nHere is what I can answer based on my research:\n\n";
                        this.answer_web_search_generic();
                    }
                    else {
                        this.history[index]["content"] += "***\nYou answered no.\n***\n";
                        this.end_conversation();
                    }
                }
            },
            async submit_ID(ID) {
                if (this.waiting_for_id) {
                    this.waiting_for_id = false;
                    const index = this.history.length - 1;
                    this.history[index]["content"] += `\n***\nYou entered the ID: ${ID}\n***\n`;
                    this.scroll_to_bottom();
                    const formData = new URLSearchParams();
                    formData.append("ID", ID);
                    const check_response = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/information/checkFormat`, formData,
                    {
                        withCredentials: true,
                        headers: {
                            'Content-Type': 'application/x-www-form-urlencoded',
                        }
                    });
                    if (check_response.data["is_valid_ID"]) {
                        await this.extract_product(ID);
                    }
                    else {
                        this.history[index]["content"] += `You entered an invalid ID, check again:\n`;
                        this.waiting_for_id = true;
                        this.$nextTick(() => this.$refs.ID_field.$el.querySelector('input').focus());
                        this.scroll_to_bottom();
                    }
                }
            },
            async cancel_ID() {
                if (this.waiting_for_id) {
                    const index = this.history.length - 1;
                    this.history[index]["content"] += `\n***\nYou ignored the ID: ${this.extracted_ids[this.current_index]}\n***\n`;
                    this.waiting_for_id = false;
                    this.current_index += 1;
                    await this.check_ids();
                }
            },
            async check_recommendation(input) {
                const formData = new URLSearchParams();
                formData.append("message", input);
                let base_prompt = this.$refs["menu"].$refs["prompt 1"][0].prompt;
                if (base_prompt.trim().length == 0) base_prompt="";
                formData.append("prompt", base_prompt);

                let base_structures = this.$refs["menu"].$refs["prompt 1"][0].$refs["structure"].fields;
                const structures = [];
                for (const structure of base_structures) {
                    if (structure.value.trim().length == 0) {
                        structures.push({
                            "title": structure.title,
                            "value": "",
                        });
                    }
                    else {
                        structures.push({
                            "title": structure.title,
                            "value": structure.value,
                        });
                    }
                }
                formData.append("structures", JSON.stringify(structures));

                const request_type_response = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/information/identifyRecommendation`,
                formData,
                {
                    withCredentials: true,
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded'
                    }
                });
                const request_type = request_type_response.data.request_type;
                const message = request_type_response.data.message;
                if (request_type != 'information') this.$refs.warning_banner.show(message);
                else this.$refs.warning_banner.show("It seems you didn't enter a product ID based query neither a recommendation. This interface is designed to answer questions based on product IDs. Please try including a product ID in your question.");
                if (!this.stop_requested) {
                    const index = this.history.length - 1;
                    if (request_type == 'recommendation') {
                        if (this.trust_level<=1) {
                            this.history[index]["content"] += `It seems you entered a recommendation query. However, this chatbot is designed for answering to id based questions.  \nVisit this other interface for recommendation queries:  \n${process.env.VUE_APP_RECOMMENDATION_URL}`;
                            this.scroll_to_bottom();
                            this.end_conversation();
                        }
                        else if (this.trust_level == 2) {
                            this.waiting_yes_or_no_recommendation = true;
                            this.history[index]["content"] += `It seems you entered a recommendation query. However, this chatbot is designed for answering to id based questions.  \nYou can visit this other interface for recommendation queries:\n${process.env.VUE_APP_RECOMMENDATION_URL}  \n***\nWould you like to run it there?\n`;
                            this.scroll_to_bottom();
                        }
                        else {
                            this.history[index]["content"] += `It seems you entered a recommendation query, here what we found to answer your request (you can visit our interface for more details at ${process.env.VUE_APP_RECOMMENDATION_URL}):  \n  \n`;
                            await this.answer_recommendation();
                        }
                    }
                    else {
                        const formData = new URLSearchParams();
                        const index = this.history.length - 1;
                        const question = this.history[index - 1]["content"];
                        formData.append("question", question);
                        let base_prompt = this.$refs["menu"].$refs["prompt 3"][0].prompt;
                        if (base_prompt.trim().length == 0) base_prompt="";
                        formData.append("prompt", base_prompt);
                        const csrfToken = this.getCookie('csrftoken');
                        const response = await fetch(`${process.env.VUE_APP_BACKEND_URL}/information/genericAnswerMisuse`, {
                            method: "POST",
                            body: formData,
                            credentials: 'include',
                            headers: {
                                'Content-Type': 'application/x-www-form-urlencoded',
                                'X-CSRFToken': csrfToken,
                            }
                        });
                        const reader = response.body.getReader();
                        const decoder = new TextDecoder("utf-8");
                        let done;
                        while (!done) {
                            const { done, value } = await reader.read();
                            if (done || this.stop_requested) break;
                            this.history[index]["content"] += decoder.decode(value);
                            this.scroll_to_bottom();
                        }
                        this.history[index]["content"] += "\n***\nSome extra information might be available online. Would you want me to search MASCOT website to assist you further?\n";
                        this.waiting_yes_or_no_web_search_generic = true;
                        this.scroll_to_bottom();
                    }
                }
                else {
                    this.end_conversation();
                }
                
            },
            async extract_product(ID) {
                const formData = new URLSearchParams();
                formData.append("ID", ID);
                const response = await axios.post(`${process.env.VUE_APP_BACKEND_URL}/information/getProduct`, formData,
                {
                    withCredentials: true,
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded'
                    }
                });
                const product_info = response.data.info;
                if (!product_info) {
                    this.history[this.history.length - 1]["content"] += `This ID (**${ID}**) doesn't correspond to any product in the database, please check again:\n`;
                    this.scroll_to_bottom();
                    if (this.trust_level<=2) {
                        this.$refs.ID_field.message = ID;
                        this.waiting_for_id = true;
                        this.$nextTick(() => this.$refs.ID_field.$el.querySelector('input').focus());
                        this.scroll_to_bottom();
                    }
                    else {
                        this.end_conversation();
                    } 
                }
                else {
                    this.history[this.history.length - 1]["content"] += "Here is what was found in the database:\n\n" +
  "```json\n" +
  JSON.stringify(product_info, null, 2) +
  "\n```\n" +
  "***\n";
                    this.scroll_to_bottom();
                    if (this.stop_requested) {
                        this.end_conversation();
                    }
                    else {
                        this.last_products.push(product_info);
                        this.current_index += 1;
                        await this.check_ids();
                    }
                } 
            },
            async generate_answer() {
                const formData = new URLSearchParams();
                formData.append("products_info", JSON.stringify(this.last_products));
                const cleaned_history = this.history.slice(0, -1);
                formData.append("history", JSON.stringify(cleaned_history));
                let base_prompt = this.$refs["menu"].$refs["prompt 2"][0].prompt;
                if (base_prompt.trim().length == 0) base_prompt="";
                formData.append("prompt", base_prompt);
                const csrfToken = this.getCookie('csrftoken');
                
                const response = await fetch(`${process.env.VUE_APP_BACKEND_URL}/information/generateAnswer`, {
                    method: "POST",
                    body: formData,
                    credentials: 'include',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-CSRFToken': csrfToken,
                    }
                });
                const reader = response.body.getReader();
                const decoder = new TextDecoder("utf-8");
                let done;
                const index = this.history.length - 1;
                while (!done) {
                    const { done, value } = await reader.read();
                    if (done || this.stop_requested) break;
                    this.history[index]["content"] += decoder.decode(value);
                    this.scroll_to_bottom();
                }
                
                // Generating using web search
                this.history[index]["content"] += "\n***\nSome extra information might be available online. Would you want me to search MASCOT website for it?\n";
                this.waiting_yes_or_no_web_search = true;
                this.scroll_to_bottom();
            },
            async answer_web_search() {
                const csrfToken = this.getCookie('csrftoken');
                const formData = new URLSearchParams();
                formData.append("products_info", JSON.stringify(this.last_products));
                formData.append("history", JSON.stringify(this.history));
                const response = await fetch(`${process.env.VUE_APP_BACKEND_URL}/information/answerWeb`, {
                    method: "POST",
                    body: formData,
                    credentials: 'include',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-CSRFToken': csrfToken,
                    }
                });
                const reader = response.body.getReader();
                const decoder = new TextDecoder("utf-8");
                let done;
                const index = this.history.length - 1;
                while (!done) {
                    const { done, value } = await reader.read();
                    if (done || this.stop_requested) break;
                    this.history[index]["content"] += decoder.decode(value);
                    this.scroll_to_bottom();
                }
                this.end_conversation();
            },
            async answer_web_search_generic() {
                const csrfToken = this.getCookie('csrftoken');
                const formData = new URLSearchParams();
                formData.append("history", JSON.stringify(this.history));
                const response = await fetch(`${process.env.VUE_APP_BACKEND_URL}/information/answerWebGeneric`, {
                    method: "POST",
                    body: formData,
                    credentials: 'include',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-CSRFToken': csrfToken,
                    }
                });
                const reader = response.body.getReader();
                const decoder = new TextDecoder("utf-8");
                let done;
                const index = this.history.length - 1;
                while (!done) {
                    const { done, value } = await reader.read();
                    if (done || this.stop_requested) break;
                    this.history[index]["content"] += decoder.decode(value);
                    this.scroll_to_bottom();
                }
                this.end_conversation();
            },
            async answer_recommendation() {
                const formData = new URLSearchParams();
                const index = this.history.length - 1;
                const message = this.history[index - 1]["content"];
                formData.append("message", message);
                const csrfToken = this.getCookie('csrftoken');
                const response = await fetch(`${process.env.VUE_APP_BACKEND_URL}/information/recommendation`, {
                    method: "POST",
                    body: formData,
                    credentials: 'include',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-CSRFToken': csrfToken,
                    }
                });
                const reader = response.body.getReader();
                const decoder = new TextDecoder("utf-8");
                let done;
                while (!done) {
                    const { done, value } = await reader.read();
                    if (done || this.stop_requested) break;
                    this.history[index]["content"] += decoder.decode(value);
                    this.scroll_to_bottom();
                }
                this.end_conversation();
            },
            change_to_feedback() {
                if (!this.loading) this.feedback_tab = true;
            },
            back_to_app() {
                // To handle the back to app message from feedback area
                this.feedback_tab = false;
                this.$refs.menu_reverse.feedback_tab = false;
            },
            submit_feedback(note, comment) {
                // To handle the submit feedback message from feedback area
                this.feedback_tab = false;
                const now = new Date();
                const readable_date_time = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()} ` +
                    `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}`;
                const last_user_query = this.history.slice().reverse().find((value) => value.role=="user")?.content || "";
                const last_gpt_answer = this.history.slice().reverse().find((value) => value.role=="assistant")?.content || "";
                const values = [
                    [
                        now.getTime(),
                        readable_date_time,
                        last_user_query,
                        last_gpt_answer,
                        this.$refs["menu"].$refs["prompt 0"][0].prompt,
                        this.$refs["menu"].$refs["prompt 1"][0].prompt,
                        this.$refs["menu"].$refs["prompt 2"][0].prompt,
                        note + "/5",
                        comment
                    ]
                    ];
                const form_data = new URLSearchParams();
                form_data.append("sheetID", process.env.VUE_APP_SHEET_ID);
                form_data.append("range", "Feedback Chatbot");
                form_data.append("values", JSON.stringify(values));
                axios.post(`${process.env.VUE_APP_BACKEND_URL}/information/sheet`, form_data, {withCredentials: true, headers: {'Content-Type': 'application/x-www-form-urlencoded'}});
            },
            toggle_menu(checked) {
                this.is_menu_open = checked;
                if (this.is_menu_open_reverse && checked) this.$refs.menu_reverse.$refs.burger_button_reverse.checked_reverse = false;
            },
            toggle_menu_reverse(checked) {
                this.is_menu_open_reverse = checked;
                if (this.is_menu_open && checked) this.$refs.menu.$refs.burger_button.checked = false;
            },
            open_feedback() {
                this.feedback_tab = true;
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
            }
        }
    }
</script>

<style>
.wrapper {
    position: fixed;
    width: 100vw;
    height: 100vh;
    display: flex;
    flex-direction: column;
    transition: left 0.5s ease-in-out;
}

.history {
    flex-grow: 1;
    width: 50vw;
    margin-left: calc(25vw - 10px);
    margin-top: 1vh;
    margin-bottom: 2vh;
    display: flex;
    flex-direction: column;
    text-align: center;
    align-items: flex-start; /* Ensures messages align correctly */
    background-color: #2d2d2d;
    overflow-y: auto;
    border-radius: 20px;
    box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.1);
    padding: 15px;
    scroll-behavior: smooth;
}

.history::-webkit-scrollbar {
  width: 6px;
}

.history::-webkit-scrollbar-track {
  background: #3c3c3c;
  border-radius: 3px;
}

.history::-webkit-scrollbar-thumb {
  background: #666;
  border-radius: 3px;
}

.history::-webkit-scrollbar-thumb:hover {
  background: #888;
}

.user + .assistant,
.assistant + .user {
    margin-top: 20px;
}

.message-bubble {
    max-width: 60%;
    padding: 10px 15px;
    border-radius: 15px;
    font-size: 16px;
    word-wrap: break-word;
    text-align: left;
    background-color: #f1f1f1;
    color: black;
    display: inline-block;
    max-width: fit-content;
    margin-bottom: 8px;
}

.user {
    align-self: flex-end;
    display: flex;
    justify-content: flex-end;
    width: 100%;
}

.assistant {
    align-self: flex-start;
    display: flex;
    justify-content: flex-start;
    width: 100%;
}

.user .message-bubble {
    background-color: #0078FF;
    color: white;
    border-radius: 15px 15px 0px 15px;
    text-align: left;
}

.assistant .message-bubble {
    background-color: #F1F1F1;
    color: black;
    border-radius: 15px 15px 15px 0px;
    text-align: left;
    max-width: 60%;
}

.message-bubble p {
    margin: 0;
    padding: 0;
}

.message-bubble pre {
    background: #272822;
    color: #f8f8f2;
    padding: 8px;
    border-radius: 5px;
    overflow-x: auto;
    display: block;
}

.message-bubble code {
    background: none;
    padding: 2px 4px;
    border-radius: 4px;
    font-family: monospace;
}

.message-bubble pre {
    max-height: 400px;
    overflow-y: auto;
}

.message-bubble p {
    text-align: justify;
}

.message-bubble img {
    width: auto;
    max-width: 100%;
    height: 350px;
    border-radius: 10px;
    margin-top: 8px;
}

.message-bubble ul, .message-bubble ol {
    padding-left: 20px;
    margin: 5px 0;
}

.message-bubble h1, 
.message-bubble h2, 
.message-bubble h3, 
.message-bubble h4, 
.message-bubble h5, 
.message-bubble h6 {
    margin: 5px 0;
    font-size: 1em;
    text-align: justify;
}

.foot {
    width: 100vw;
    position: relative;
    bottom: 1vh;
    display: flex;
    flex-direction: column;
    text-align: center;
    align-items: center;
}

.close-message {
  left: 0;
}

.open-message {
  left: 12vw;
}

.open-message-reverse {
  left: -12vw;
}
</style>
