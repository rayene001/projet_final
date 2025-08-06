import axios from 'axios';

const GEMINI_API_URL = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent'; // Remplacez par l'URL réelle de l'API Gemini
const API_KEY = process.env.REACT_APP_GEMINI_API_KEY;

export const getGeminiResponse = async (prompt) => {
  try {
    const response = await axios.post(
      `${GEMINI_API_URL}/chat`,
      { prompt: prompt },
      { headers: { Authorization: `Bearer ${API_KEY}` } }
    );
    return response.data.response; // Ajustez selon la structure de la réponse
  } catch (error) {
    console.error('Erreur API Gemini:', error);
    return 'Erreur lors de l\'appel à l\'API';
  }
};