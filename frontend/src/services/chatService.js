
import API from "./api";

export const sendChatMessage = async (
  message,
  userId,
  history,
  onToken
) => {
  const response = await fetch(
    `${API.defaults.baseURL}/chat/stream`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        user_id: userId,
        history,
      }),
    }
  );

  if (!response.ok) {
    throw new Error("Unable to connect to chatbot.");
  }

  if (!response.body) {
    throw new Error("Streaming is not supported by this response.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();

    if (done) break;

    buffer += decoder.decode(value, { stream: true });

    const events = buffer.split("\n\n");
    buffer = events.pop();

    for (const event of events) {
      const dataLine = event
        .split("\n")
        .find((line) => line.startsWith("data: "));

      if (!dataLine) continue;

      const data = JSON.parse(dataLine.slice(6));

      if (data.token) {
        onToken(data.token);
      }

      if (data.error) {
        throw new Error(data.error);
      }
    }
  }

  buffer += decoder.decode();

  if (buffer.trim()) {
    const dataLine = buffer
      .split("\n")
      .find((line) => line.startsWith("data: "));

    if (dataLine) {
      const data = JSON.parse(dataLine.slice(6));

      if (data.token) onToken(data.token);
      if (data.error) throw new Error(data.error);
    }
  }
};
