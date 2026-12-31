
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000/api";

// Upload PDF files
export async function uploadPDFs(files) {
  const formData = new FormData();

  files.forEach((file) => {
    formData.append("files", file);
  });

  const response = await fetch(`${API_BASE_URL}/upload`, {
    method: "POST",
    body: formData,
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "PDF upload failed");
  }

  return data;
}

// Create a new conversation
export async function createConversation() {
  const response = await fetch(`${API_BASE_URL}/conversations`, {
    method: "POST",
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to create conversation");
  }

  return data;
}

// Get all conversations
export async function getConversations() {
  const response = await fetch(`${API_BASE_URL}/conversations`);

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to load conversations");
  }

  return data;
}

// Get messages from one conversation
export async function getConversation(conversationId) {
  const response = await fetch(
    `${API_BASE_URL}/conversations/${conversationId}`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to load conversation");
  }

  return data;
}

// Send a message in an existing conversation
export async function sendConversationMessage(conversationId, question) {
  const response = await fetch(
    `${API_BASE_URL}/conversations/${conversationId}/messages`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ question }),
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to send message");
  }

  return data;
}

// Check backend availability
export async function checkBackend() {
  const response = await fetch(`${API_BASE_URL}/health`);

  if (!response.ok) {
    throw new Error("Backend is unavailable");
  }

  return response.json();
}
