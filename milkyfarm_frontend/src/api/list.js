import api from '../api';
import { toArray } from '../utils/toArray';

export async function fetchList(url, params) {
  const { data } = await api.get(url, { params });
  return toArray(data);
}
export async function fetchDetail(url, id) {
  const { data } = await api.get(`${url}${id}/`);
  return data;
}
export async function createItem(url, payload) {
  const { data } = await api.post(url, payload);
  return data;
}
export async function updateItem(url, id, payload) {
  const { data } = await api.put(`${url}${id}/`, payload);
  return data;
}
export async function patchItem(url, id, payload) {
  const { data } = await api.patch(`${url}${id}/`, payload);
  return data;
}
export async function deleteItem(url, id) {
  await api.delete(`${url}${id}/`);
  return true;
}
