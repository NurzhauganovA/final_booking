/** Format money for UI cards (uses browser Intl). */
export function formatMoney(amount: number, currency: string): string {
  const code = currency.length === 3 ? currency.toUpperCase() : 'USD';
  try {
    return new Intl.NumberFormat(undefined, { style: 'currency', currency: code }).format(amount);
  } catch {
    return `${code} ${amount.toFixed(2)}`;
  }
}
