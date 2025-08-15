<!-- The 5 stars from the feedback area -->

<template>
  <div
    class="rating-display"
    style="font-size: 50px;"
  >
    <div style="height: 50px; width: 50px; position: absolute; left:0px;"
    @click="handle_click(0)"
    @mouseover="hovered_star = 0"></div>
    <div class="stars">
      <svg
        v-for="star_value in 5"
        :key="star_value"
        viewBox="0 0 24 24"
        class="star-svg"
        @click="handle_click(star_value)"
        @mouseover="hovered_star = star_value"
        @mouseleave="hovered_star = null"
      >
        <path
          :fill="get_star_color(star_value)"
          d="M12 .587l3.668 7.431 8.2 1.192-5.934 5.787 
              1.402 8.168L12 18.896l-7.336 3.86 
              1.402-8.168L.132 9.21l8.2-1.192z"
        />
      </svg>
    </div>
  </div>

</template>
  
<script>
  export default {
    name: "rating_display",
    emits: ["emit_rating"],
    data() {
      return {
        rating: 0,
        hovered_star: 0,
      };
    },
    methods: {
      handle_click(value) {
        // Emit a message to notify the new rating szlzcted
        this.rating = value;
        this.$emit("emit_rating", this.rating);
      },
      get_star_color(star_value) {
        // Change the color of the stars on hover
        if (this.hovered_star == null) {
          return (star_value <= this.rating) ? "#FFD700" : "#e0e0e0";
        }
        if (this.hovered_star !== null && star_value <= this.hovered_star) {
          return "#FFD700";
        }
        return "#e0e0e0";
      },
    },
  };
</script>
  
<style scoped>
  .rating-display {
    position: relative;
    display: inline-block;
    line-height: 1;
    cursor: pointer;
    padding-left: 50px;
  }
  
  .stars {
    display: flex;
    align-items: center;
  }
  
  .star-svg {
    width: 1em;
    height: 1em;
    flex-shrink: 0;
    margin-right: 0.25em;
    cursor: pointer;
  }
</style>