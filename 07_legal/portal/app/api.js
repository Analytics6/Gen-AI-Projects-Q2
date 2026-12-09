export async function request(path, body) {
  const response = await fetch('/api/' + path, {
    cache: 'no-store',
    ...(body === undefined ? {} : {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(body)
    })
  });
  const data = await response.json();
  if (!response.ok) throw Object.assign(new Error(typeof data.detail === 'string' ? data.detail : 'Check the submitted fields.'), {
    status: response.status
  });
  return data;
}