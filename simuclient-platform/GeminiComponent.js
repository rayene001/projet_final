import { useState } from 'react';
import { getGeminiResponse } from './geminiService';

function GeminiComponent() {
  const [input, setInput] = useState('');
  const [response, setResponse] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    const geminiResponse = await getGeminiResponse(input);
    setResponse(geminiResponse);
  };

  return (
    <div>
      <form onSubmit={handleSubmit}>
        <input value={input} onChange={(e) => setInput(e.target.value)} />
        <button type="submit">Envoyer</button>
      </form>
      <p>Réponse : {response}</p>
    </div>
  );
}

export default GeminiComponent;