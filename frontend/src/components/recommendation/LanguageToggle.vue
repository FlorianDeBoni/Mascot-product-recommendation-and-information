<template>
  <div class="toggle-wrapper">
    <label class="switch">
      <input id="language-toggle" type="checkbox" v-model="is_danish" @change="toggle_language" />
      <span class="slider"></span>
    </label>
    <span class="flag-text">{{ is_danish ? 'Mit input er på dansk' : 'My input is in English' }}</span>
  </div>
</template>


<script>
export default {
  name: 'Language_toggle',
  data() {
    return {
      current_lang: 'en',
    };
  },
  computed: {
    is_danish: {
      get() {
        return this.current_lang === 'da';
      },
      set(val) {
        this.current_lang = val ? 'da' : 'en';
      },
    },
  },
  methods: {
    is_danish_input() {
      return this.current_lang === 'da';
    },
    toggle_language() {
      if (this.$i18n) {
        this.$i18n.locale = this.current_lang;
      }
    },
  },
  mounted() {
    if (this.$i18n) {
      this.current_lang = this.$i18n.locale;
    }
  },
};
</script>

<style scoped>
.toggle-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 16px;
  margin: 10px 0;
}

.flag-text {
  white-space: nowrap;
  font-weight: bold;
}

.switch {
  position: relative;
  display: inline-block;
  width: 70px;
  height: 38px;
}

.switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.slider {
  display: flex;
  align-items: center;
  justify-content: center;
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #ccc;
  transition: 0.4s;
  border-radius: 34px;
  font-size: 20px;
}

input:checked+.slider {
  background-color: #0077cc;
}

.slider::before {
  content: "";
  position: absolute;
  height: 28px;
  width: 28px;
  left: 5px;
  bottom: 5px;
  background-color: white;
  transition: 0.4s;
  border-radius: 50%;
}

input:checked+.slider::before {
  transform: translateX(32px);
}
</style>