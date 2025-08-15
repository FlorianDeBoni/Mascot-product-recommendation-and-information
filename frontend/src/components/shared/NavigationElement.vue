<template>
    <button :style="selected ? { background: 'linear-gradient(90deg, rgb(0, 200, 0) 20%, rgb(0, 97, 0) 100%)' } : {}" @click="redirecting">
        <span class="label">{{ text }}</span>
        <span class="icon">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24"><path fill="none" d="M0 0h24v24H0z"></path><path fill="currentColor" d="M16.172 11l-5.364-5.364 1.414-1.414L20 12l-7.778 7.778-1.414-1.414L16.172 13H4v-2z"></path></svg>
        </span>
    </button>
</template>

<script>
    export default {
        props: {
            text: {
                type: String,
                default: "Next",
                required: true,
            },
            selected: {
                type: Boolean,
                default: false,
                required: true,
            },
            redirect: {
                type: String,
                default: '',
                required: true,
            }
        },
        methods: {
            redirecting() {
                if (this.redirect!='') window.location.href=this.redirect;
            },
        },
    }
</script>

<style scoped>
button {
  width: 100%;
  cursor: pointer;
  position: relative;
  font-size: 14px;
  letter-spacing: 3px;
  height: 3em;
  padding: 0 3em;
  background-color: #757575;
  color: #fff;
  text-transform: uppercase;
  overflow: hidden;
  border: 3px solid #000000;
  margin-top: 5px;
  margin-bottom: 5px;
}

button::before {
  content: '';
  display: block;
  position: absolute;
  z-index: 0;
  bottom: 0;
  left: 0;
  height: 0px;
  width: 100%;
  background: linear-gradient(90deg, rgb(0, 200, 0) 20%, rgb(0, 97, 0) 100%);
  transition: 0.2s;
}

button .label {
  position: relative;
}

button .icon {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 3em;
  width: 3em;
  position: absolute;
  top: 3em;     /* start below the button */
  left: 0;      /* now appears on the left */
  opacity: 0;
  transition: 0.4s;
}

button:hover::before {
  height: 100%;
}

button:hover .icon {
  top: 0;
  opacity: 1;
}
</style>
  