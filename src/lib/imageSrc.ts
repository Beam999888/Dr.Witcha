import localImages from '../data/localImages.json';

/**
 * dusit.ac.th serves these photos at full camera resolution — measured average
 * 748 KB, with some taking 11-22 seconds. A grid of 294 of them is ~215 MB from
 * one slow origin, so the deployed page stays dark for minutes.
 *
 * scripts/localize_images.py copies the photos the grids show into public/img
 * at 800px wide, and records them here. Anything it hasn't fetched (album
 * slideshows, or a partial run) keeps its original URL, so this is always safe
 * to call.
 */
const map = localImages as Record<string, string>;

export function imageSrc(url: string | undefined | null): string {
  if (!url) return '';
  return map[url] || url;
}

/** True when the photo is served from our own CDN rather than dusit.ac.th. */
export function isLocalImage(url: string | undefined | null): boolean {
  return !!url && !!map[url];
}
