export const countries = ['Australia', 'Canada', 'Germany', 'India', 'Japan', 'Singapore', 'United Kingdom', 'United States'];
export const departments = ['Engineering', 'Finance', 'Marketing', 'Operations', 'People', 'Product', 'Sales', 'Support'];
export const currencies = ['AUD', 'CAD', 'EUR', 'GBP', 'INR', 'JPY', 'SGD', 'USD'];
export const today = new Date().toISOString().slice(0, 10);

export async function api(path, options) {
  const response = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...options });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Something went wrong. Please try again.');
  return result;
}

export function money(amount, currency) {
  if (amount == null || !currency) return '—';
  try { return new Intl.NumberFormat('en', { style: 'currency', currency, maximumFractionDigits: 0 }).format(amount); }
  catch { return `${currency} ${Math.round(amount).toLocaleString()}`; }
}
