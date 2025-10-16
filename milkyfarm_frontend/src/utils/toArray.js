// src/utils/toArray.js
export function toArray(data) {
  if (Array.isArray(data)) return data;
  if (data && Array.isArray(data.results)) return data.results;
  if (data && Array.isArray(data.items)) return data.items;
  if (data && Array.isArray(data.data)) return data.data;
  return [];
}

// default export ham beramiz — import toArray from '...'; ishlashi uchun
export default toArray;
