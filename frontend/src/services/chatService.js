import API from "./api";

const wait = (ms) =>
  new Promise((resolve) => setTimeout(resolve, ms));

export const sendChatMessage = async (
  message,
  userId,
  history,
  onToken
) => {
  const url = `${API.defaults.baseURL}/chat/stream`;

  const requestOptions = {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      message,
      user_id: userId,
      history,
    }),
    signal: AbortSignal.timeout(120000),
  };

  let response;

  // Retry once if the server is waking up.
  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      response = await fetch(url, requestOptions);

      if (
        attempt === 0 &&
        [502, 503, 504].includes(response.status)
      ) {
        await response.body?.cancel();
        await wait(4000);
        continue;
      }

      break;
    } catch (error) {
      if (attempt === 0) {
        await wait(4000);
        continue;
      }

      throw error;
    }
  }

  if (!response.ok) {
    throw new Error("Unable to connect to chatbot.");
  }

  if (!response.body) {
    throw new Error("Streaming is not supported.");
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

      if (data.token) onToken(data.token);
      if (data.error) throw new Error(data.error);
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