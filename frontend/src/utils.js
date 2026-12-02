export const money = (v) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(v || 0);
export const num = (v) => new Intl.NumberFormat("en-IN").format(v || 0);
