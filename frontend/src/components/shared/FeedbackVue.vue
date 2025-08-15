<!-- The feedback area -->

<template>
  <div class="feedback-container">
    <h2>Provide a feedback</h2>
    <div style="text-align: justify; margin-bottom: 3px;">This section will send to our teams the eventual input you wrote as
      well as the eventual result you may have got from the chatbot, your rating and the comment. Those elements are useful for us to
      replicate the comportment you encountered to better understand it.</div>
    <FeedBackStars ref="stars" style="left: -20px;" @emit_rating="update_note" />
    <textarea id="feedback-comment" v-model="comment" placeholder="Comment what is good or wrong with your current result..."
      class="feedback-textarea"></textarea>
    <button @click="submit_feedback" class="submit-button">
      Submit Feedback
    </button>
    <button class="submit-button" @click="back_to_app">
      Go back to the tool
    </button>
  </div>
</template>

<script>
import FeedBackStars from "./FeedBackStars.vue";

export default {
  emits: [
    "submitted",
    "back_to_app"
  ],
  components: {
    FeedBackStars
  },
  props: {
    text: {
      // The header text displayed
      type: String,
      required: true,
      default: "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum",
    },
  },
  data() {
    return {
      note: 0,
      comment: "",
    };
  },
  methods: {
    back_to_app() {
      // To notify the feedback has been quitted
      this.$emit("back_to_app");
    },
    update_note(new_note) {
      this.note = new_note;
    },
    submit_feedback() {
      if (this.comment.trim().length == 0) {
        alert("Please provide a comment before submitting!");
        return;
      }
      this.$emit("submitted", this.note, this.comment);
      this.note = 0;
      this.$refs.stars.rating = 0;
      this.$refs.stars.hovered_star = 0;
      this.comment = "";
      alert("Feedback successfully submitted!");
    }
  }
};
</script>

<style scoped>
.feedback-container {
  z-index: 10000000000000;
  width: 30%;
  text-align: center;
  background: #fff;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
}

h2 {
  font-size: 1.5rem;
  margin-bottom: 10px;
}

.rating-text {
  font-size: 1.2rem;
  margin: 10px 0;
}

.feedback-textarea {
  width: 80%;
  height: 25vh;
  margin-top: 10px;
  padding: 10px;
  font-size: 1rem;
  border-radius: 5px;
  border: 1px solid #ddd;
  resize: none;
}

.submit-button {
  margin-top: 15px;
  padding: 10px 15px;
  font-size: 1rem;
  background: #28a745;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  transition: 0.3s;
  margin: 10px;
}

.submit-button:hover {
  background: #218838;
}

.thank-you {
  margin-top: 15px;
  font-size: 1.2rem;
  color: #28a745;
}
</style>