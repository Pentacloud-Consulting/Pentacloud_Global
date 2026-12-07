const https = require('https');

function extractImageFromPost(post) {
  const featuredMedia = post._embedded?.['wp:featuredmedia']?.[0];
  if (featuredMedia?.source_url) {
    return featuredMedia.source_url;
  }
  const mediaSizes = featuredMedia?.media_details?.sizes;
  if (mediaSizes) {
    const sizeObj = mediaSizes.large || mediaSizes.medium_large || mediaSizes.full || mediaSizes.medium;
    if (sizeObj?.source_url) return sizeObj.source_url;
  }
  if (post.content?.rendered) {
    const match = post.content.rendered.match(/<img[^>]+src=["']([^"']+)["']/i);
    if (match && match[1]) {
      let imgUrl = match[1];
      if (imgUrl.startsWith('//')) imgUrl = 'https:' + imgUrl;
      return imgUrl;
    }
  }
  if (post.excerpt?.rendered) {
    const match = post.excerpt.rendered.match(/<img[^>]+src=["']([^"']+)["']/i);
    if (match && match[1]) {
      let imgUrl = match[1];
      if (imgUrl.startsWith('//')) imgUrl = 'https:' + imgUrl;
      return imgUrl;
    }
  }
  return 'https://images.unsplash.com/photo-1518770660439-4636190af475?w=800';
}

const req = https.request({
  hostname: '82.180.142.220',
  port: 443,
  path: '/wp-json/wp/v2/posts?_embed&per_page=10',
  method: 'GET',
  headers: { 'Host': 'pentacloudconsulting.com', 'User-Agent': 'Pentacloud-NextJS/1.0' },
  rejectUnauthorized: false,
}, (res) => {
  let data = '';
  res.on('data', chunk => data += chunk);
  res.on('end', () => {
    const posts = JSON.parse(data);
    posts.forEach((p, i) => {
      console.log(`[${i}] ${p.title?.rendered.slice(0, 45)}...`);
      console.log('    Extracted Image:', extractImageFromPost(p));
    });
  });
});
req.end();
