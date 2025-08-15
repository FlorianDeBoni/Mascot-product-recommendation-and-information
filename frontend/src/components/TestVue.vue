<template>
  <SinglePrompt title="Title" help_text="Help text placeholder" tool="None" sub_tool="extractedKeywords" position_arrow="50%" position_text="50%" :index="1"></SinglePrompt>
</template>

<script>
import SinglePrompt from './shared/SinglePrompt.vue';

export default {
  components: {
    SinglePrompt
  }, 
};
</script>