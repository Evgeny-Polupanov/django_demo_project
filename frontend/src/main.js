import { createApp } from 'vue';
import App from './App.vue';
import index from './router';
import axios from 'axios';

axios.defaults.baseURL = 'http://localhost:8000/api/';
axios.defaults.xsrfCookieName = 'csrftoken';
axios.defaults.xsrfHeaderName = 'X-CSRFToken';
axios.defaults.withCredentials = true;

const app = createApp(App);
app.use(index);
app.mount('#app');