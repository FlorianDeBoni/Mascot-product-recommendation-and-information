<template>
    <div class="container">
      <h1>Welcome to Mascot x Center For Hybrid Intelligence tool</h1>
      <p class="subtitle">Links to the two pages:</p>
  
      <nav class="links">
        <a :href="recommendation_url" class="link">Recommendation</a>
        <a :href="information_url" class="link">Information</a>
        <a :href="log_sheet_url" class="link">Link to the log sheet</a>
      </nav>
    </div>
  </template>
  
<script>
  export default {
    data() {
      return {
        recommendation_url: process.env.VUE_APP_RECOMMENDATION_URL,
        information_url: process.env.VUE_APP_INFORMATION_URL,
        log_sheet_url: `https://docs.google.com/spreadsheets/d/${process.env.VUE_APP_SHEET_ID}/edit?usp=sharing`,
      }
    }
  }
</script>
  
  <style scoped>
  .container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    background: #f8fafc;
    padding: 2rem;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    text-align: center;
  }
  
  h1 {
    font-size: 2.5rem;
    color: #111827;
    margin-bottom: 0.5rem;
  }
  
  .subtitle {
    font-size: 1.2rem;
    color: #4b5563;
    margin-bottom: 2rem;
  }
  
  .links {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }
  
  .link {
    display: inline-block;
    padding: 0.75rem 1.5rem;
    background-color: #3b82f6;
    color: white;
    text-decoration: none;
    border-radius: 0.5rem;
    font-size: 1rem;
    transition: background-color 0.3s ease;
  }
  
  .link:hover {
    background-color: #2563eb;
  }
  </style>
  