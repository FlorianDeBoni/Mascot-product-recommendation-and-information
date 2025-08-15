<!-- The loading screen -->

<template>
  <div>
    <div style="background-color: aqua; opacity: 0.5; height: 100vh; width: 100vw; position: relative;"></div>
    <div class="loader-container">
      <div class="loader"></div>
    </div>
    <p
      style="position: absolute; height: 10vh; width: 80vw; top:65vh; left:10vw; text-align: center; font-size: 3em; color: black; font-weight: bold; text-transform: uppercase;">
      {{ loading_dots }}
    </p>
  </div>
</template>

<script>
export default {
  props: {
    message: {
      // The message displayed
      type: String,
      default: "Loading",
      required: true,
    },
  },
  data() {
    return {
      loading_dots: this.message,
      interval: null,
    };
  },
  mounted() {
    this.start_loading_animation();
  },
  methods: {
    start_loading_animation() {
      // To make the dots animation
      let dots = "";
      let index = 0;
      this.interval = setInterval(() => {
        dots = ".".repeat(index + 1);
        this.loading_dots = `${this.message}${dots}`;
        index = (index + 1) % 3;
      }, 250);
    },
  },
  beforeUnmount() {
    clearInterval(this.interval);
  },
};
</script>

<style>
:root {
  --loader-scale: 2;
}

.loader-container {
  position: fixed;
  top: 40vh;
  left: 50vw;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.loader {
  box-sizing: border-box;
  border-style: solid;
  border-width: calc(40px * var(--loader-scale)) calc(60px * var(--loader-scale)) calc(30px * var(--loader-scale)) calc(60px * var(--loader-scale));
  border-color: #3760C9 #96DDFC #96DDFC #36BBF7;
  animation: envFloating 1s ease-in infinite alternate;
  transform: scale(var(--loader-scale));
}

.loader:after {
  content: "";
  position: absolute;
  right: calc(62px * var(--loader-scale));
  top: calc(-40px * var(--loader-scale));
  height: calc(70px * var(--loader-scale));
  width: calc(50px * var(--loader-scale));
  background-image: linear-gradient(#fff calc(45px * var(--loader-scale)), transparent 0),
    linear-gradient(#fff calc(45px * var(--loader-scale)), transparent 0),
    linear-gradient(#fff calc(45px * var(--loader-scale)), transparent 0);
  background-repeat: no-repeat;
  background-size: calc(30px * var(--loader-scale)) calc(4px * var(--loader-scale));
  background-position: calc(0px * var(--loader-scale)) calc(11px * var(--loader-scale)),
    calc(8px * var(--loader-scale)) calc(35px * var(--loader-scale)),
    calc(0px * var(--loader-scale)) calc(60px * var(--loader-scale));
  animation: envDropping 0.75s linear infinite;
}

@keyframes envFloating {
  0% {
    transform: translate(-2px, -5px) scale(var(--loader-scale));
  }

  100% {
    transform: translate(0, 5px) scale(var(--loader-scale));
  }
}

@keyframes envDropping {
  0% {
    background-position: calc(100px * var(--loader-scale)) calc(11px * var(--loader-scale)),
      calc(115px * var(--loader-scale)) calc(35px * var(--loader-scale)),
      calc(105px * var(--loader-scale)) calc(60px * var(--loader-scale));
    opacity: 1;
  }

  50% {
    background-position: calc(0px * var(--loader-scale)) calc(11px * var(--loader-scale)),
      calc(20px * var(--loader-scale)) calc(35px * var(--loader-scale)),
      calc(5px * var(--loader-scale)) calc(60px * var(--loader-scale));
  }

  60% {
    background-position: calc(-30px * var(--loader-scale)) calc(11px * var(--loader-scale)),
      calc(0px * var(--loader-scale)) calc(35px * var(--loader-scale)),
      calc(-10px * var(--loader-scale)) calc(60px * var(--loader-scale));
  }

  75%,
  100% {
    background-position: calc(-30px * var(--loader-scale)) calc(11px * var(--loader-scale)),
      calc(-30px * var(--loader-scale)) calc(35px * var(--loader-scale)),
      calc(-30px * var(--loader-scale)) calc(60px * var(--loader-scale));
    opacity: 0;
  }
}
</style>
