# Affiliate Storefront + AdSense

ഒരു content creator-ന്റെ **affiliate ഉൽപ്പന്ന സൈറ്റ്**. Amazon, Flipkart, Shopsy, Meesho തുടങ്ങിയ സ്റ്റോറുകളിലേക്കുള്ള ലിങ്കുകൾ ഒരു മൊബൈൽ-ഫ്രണ്ട്ലി പേജിൽ കാണിക്കുന്നു. കൂടെ **Google AdSense** ചേർക്കാനുള്ള സൗകര്യവും, AdSense അംഗീകാരത്തിന് വേണ്ട പേജുകളും (Blog, About, Contact, Privacy Policy, Affiliate Disclosure, Terms) ഉണ്ട്.

ഡിപൻഡൻസികൾ ഒന്നും ഇല്ല. Node.js 18 അല്ലെങ്കിൽ പുതിയത് മാത്രം മതി.

## 1. കമ്പ്യൂട്ടറിൽ പ്രവർത്തിപ്പിക്കാൻ

```bash
npm start            # build ചെയ്ത് http://localhost:8080 ൽ കാണിക്കും
npm run preview-ads  # പരസ്യങ്ങൾ വരുന്ന സ്ഥലങ്ങൾ ഡാഷ് ബോക്സുകളായി കാണിക്കും
npm run build        # deploy ചെയ്യാനുള്ള ഫയലുകൾ ./dist ൽ ഉണ്ടാക്കും
```

`build` കഴിയുമ്പോൾ, ലൈവ് ആക്കുന്നതിന് മുമ്പ് മാറ്റേണ്ട കാര്യങ്ങളുടെ ഒരു ലിസ്റ്റ് (⚠) കാണിക്കും. അത് ശൂന്യമാക്കുക.

## 2. ഫയലുകൾ

| ഫയൽ | എന്തിന് |
|---|---|
| `data/site.json` | നിങ്ങളുടെ പേര്, ബയോ, ഫോട്ടോ, categories, affiliate tag, AdSense ID |
| `data/products.json` | ഉൽപ്പന്നങ്ങൾ (ഇവിടെയാണ് ദിവസവും ചേർക്കുന്നത്) |
| `public/images/` | നിങ്ങളുടെ ഫോട്ടോകൾ. `public/images/products/` ൽ ഉൽപ്പന്ന ചിത്രങ്ങൾ |
| `content/pages/*.md` | About, Contact, Privacy, Disclosure, Terms |
| `content/posts/*.md` | Blog ലേഖനങ്ങൾ |
| `src/style.css`, `src/app.js` | ഡിസൈനും search/filter-ഉം |

## 3. നിങ്ങളുടെ വിവരങ്ങൾ ചേർക്കാൻ (`data/site.json`)

- `name`, `bio`: ഉദാ. "Sethu Sush", "Content Creator"
- `url`: നിങ്ങളുടെ domain, ഉദാ. `https://www.yourname.com`
- `contactEmail`: Contact, Privacy പേജുകളിൽ കാണിക്കും
- `photo`, `cover`: `public/images/` ലെ ഫയൽ പേര് (ഉദാ. `/images/me.jpg`)
- `categories`: ചിപ്പുകളുടെ ക്രമം. ഉൽപ്പന്നം ഉള്ള categories മാത്രമേ കാണിക്കൂ.
- `accent`: ബട്ടൺ നിറം (കറുപ്പ് `#000000` ആണ് ആ സൈറ്റിലേത്)
- `ui`: ഏതെങ്കിലും എഴുത്ത് മലയാളത്തിലോ മറ്റോ മാറ്റാൻ. ഉദാ. `"buyNow": "വാങ്ങൂ"`. മുഴുവൻ പട്ടിക `build.js` ലെ `UI_DEFAULTS` ൽ ഉണ്ട്.

## 4. ഉൽപ്പന്നം ചേർക്കാൻ (`data/products.json`)

പുതിയ ഉൽപ്പന്നം **ലിസ്റ്റിന്റെ തുടക്കത്തിൽ** ചേർത്താൽ സൈറ്റിൽ ഏറ്റവും മുകളിൽ വരും.

**ഒറ്റ ഉൽപ്പന്നം** ("BUY NOW" ബട്ടൺ):

```json
{
  "title": "3 in 1 Peeler",
  "category": "Kitchen",
  "image": "/images/products/peeler.jpg",
  "link": "https://www.meesho.com/...നിങ്ങളുടെ affiliate ലിങ്ക്...",
  "reel": "https://www.youtube.com/shorts/xxxxx",
  "description": "ഒന്നോ രണ്ടോ വരിയിൽ നിങ്ങളുടെ സ്വന്തം അഭിപ്രായം (ഓപ്ഷണൽ)"
}
```

**Collection** (ഒന്നിലധികം ഉൽപ്പന്നങ്ങൾ, "3 ITEMS" ബാഡ്ജും "VIEW COLLECTION" ബട്ടണും):

```json
{
  "title": "String Lights",
  "category": "Lights & Decor",
  "image": "/images/products/lights.jpg",
  "reel": "https://www.youtube.com/shorts/xxxxx",
  "items": [
    { "title": "Warm white, 10 m", "link": "https://www.amazon.in/dp/...", "image": "/images/products/l1.jpg" },
    { "title": "Multicolour", "link": "https://www.flipkart.com/..." }
  ]
}
```

- `reel`, `description`, `image` (collection-ന്) എന്നിവ ഓപ്ഷണലാണ്. `title`, `category`, `link` ആണ് വേണ്ടത്.
- Store പേര് (Amazon / Flipkart / Shopsy / Meesho / Myntra / AJIO / Nykaa) ലിങ്കിൽ നിന്ന് തനിയെ തിരിച്ചറിഞ്ഞ് കാർഡിൽ കാണിക്കും. മറ്റ് ലിങ്കുകൾക്ക് `"store": "Name"` ചേർക്കാം.
- എല്ലാ affiliate ലിങ്കുകൾക്കും `rel="sponsored nofollow noopener"` തനിയെ വരും (Google ആവശ്യപ്പെടുന്നത്).
- JSON-ൽ അവസാന വരിക്ക് ശേഷം കോമ ഇടരുത്. തെറ്റിയാൽ `build` പിശക് പറയും.
- **ആദ്യം `"sample": true` ഉള്ള 8 സാമ്പിൾ ഉൽപ്പന്നങ്ങൾ ഉണ്ട്. എല്ലാം മായ്ച്ച് നിങ്ങളുടേത് ചേർക്കുക.**

## 5. Affiliate ലിങ്കുകൾ എവിടെ നിന്ന്

ഓരോ സ്റ്റോറിന്റെയും affiliate പ്രോഗ്രാമിൽ ചേർന്ന് അംഗീകാരം കിട്ടണം. ലിങ്ക് ഉണ്ടാക്കേണ്ടത് അവരുടെ ഡാഷ്ബോർഡിൽ നിന്നാണ്.

- **Amazon:** Amazon Associates (India). `site.json` ൽ `affiliate.amazonTag` ൽ നിങ്ങളുടെ tag (ഉദാ. `yourname-21`) കൊടുത്താൽ പ്ലെയിൻ `amazon.in/dp/...` ലിങ്കുകളിൽ അത് തനിയെ ചേരും. ഉള്ള tag മാറ്റില്ല. `amzn.to` ചെറിയ ലിങ്കുകളിൽ tag ഉള്ളിൽ തന്നെയുണ്ട്.
- **Flipkart, Shopsy, Meesho, Myntra:** അവയുടെ സ്വന്തം affiliate പ്രോഗ്രാമിലൂടെയോ, EarnKaro, Cuelinks, INRDeals പോലുള്ള affiliate നെറ്റ്വർക്കുകളിലൂടെയോ. ഏതൊക്കെ ലഭ്യമാണെന്ന് അവരുടെ സൈറ്റിൽ ഇപ്പോൾ നോക്കുക.
- **YouTube Shopping:** നിങ്ങൾ YouTube Partner Program-ൽ യോഗ്യരാണെങ്കിൽ ലിങ്കുകൾ അതുവഴിയും കിട്ടും.

ഓരോ പ്രോഗ്രാമിന്റെയും നിബന്ധനകൾ വായിക്കുക. ഉദാഹരണത്തിന് Amazon, API വഴിയല്ലാതെ വില കൈകൊണ്ട് എഴുതുന്നത് വിലക്കുന്നു. അതുകൊണ്ടാണ് ഈ സൈറ്റിൽ വില കാണിക്കാത്തത്. `site.json` ലെ `affiliate.disclosure` ൽ ഉള്ളത് Amazon-ന് വേണ്ട വാചകമാണ്. Amazon ഉപയോഗിക്കുന്നില്ലെങ്കിൽ അത് മാറ്റുകയോ ഒഴിവാക്കുകയോ ചെയ്യാം.

## 6. Google AdSense ചേർക്കാൻ

1. സൈറ്റ് **സ്വന്തം domain-ൽ ലൈവ് ആക്കുക** (താഴെ ഭാഗം 7). `*.pages.dev` പോലുള്ള സൗജന്യ subdomain സാധാരണ AdSense അംഗീകരിക്കില്ല.
2. [adsense.google.com](https://adsense.google.com) ൽ അക്കൗണ്ട് എടുത്ത് സൈറ്റ് ചേർക്കുക. അവിടെ കാണിക്കുന്ന **Publisher ID** (`ca-pub-...`) പകർത്തുക.
3. `data/site.json` ൽ:
   ```json
   "adsense": { "publisherId": "ca-pub-1234567890123456", "slots": {}, "inFeedEvery": 6 }
   ```
   deploy ചെയ്യുക. ഇതോടെ AdSense verification കോഡും `ads.txt` ഉം തനിയെ വരും.
4. Google സൈറ്റ് അവലോകനം ചെയ്യും (ദിവസങ്ങളോ ആഴ്ചകളോ എടുക്കാം). **അംഗീകാരം കിട്ടിയ ശേഷം** AdSense-ൽ "Ad units" ഉണ്ടാക്കി അവയുടെ slot നമ്പറുകൾ ചേർക്കുക:
   ```json
   "slots": { "inFeed": "1111111111", "bottom": "2222222222", "article": "3333333333" }
   ```
   - `inFeed`: ഉൽപ്പന്ന ഗ്രിഡിനിടയിൽ (ഓരോ `inFeedEvery` ഉൽപ്പന്നങ്ങൾക്ക് ശേഷം)
   - `bottom`: ഹോം പേജിന്റെ അടിയിൽ
   - `article`: ഓരോ ലേഖനത്തിന്റെയും അവസാനം
   
   slot ഒന്നും കൊടുത്തില്ലെങ്കിൽ AdSense-ന്റെ "Auto ads" ഡാഷ്ബോർഡിൽ നിന്ന് ഓൺ ചെയ്യാം.
5. AdSense-ൽ **Privacy & messaging** ൽ Google-ന്റെ consent message ഓൺ ചെയ്യുക. EU/UK സന്ദർശകർക്ക് ഇത് ആവശ്യമാണ്. Privacy Policy-യിലും ഇത് പറയുന്നുണ്ട്.

### AdSense അംഗീകാരം കിട്ടാൻ (പ്രധാനം)

ഉൽപ്പന്ന ലിങ്കുകൾ മാത്രമുള്ള സൈറ്റുകൾ "low value content" എന്ന കാരണത്താൽ പലപ്പോഴും നിരസിക്കപ്പെടാറുണ്ട്. അതിനാൽ:

- **സ്വന്തം വാക്കുകളിൽ എഴുതിയ ലേഖനങ്ങൾ** `content/posts/` ൽ ചേർക്കുക: buying guides, ഉൽപ്പന്ന അനുഭവങ്ങൾ, താരതമ്യങ്ങൾ. എത്ര വേണമെന്ന് Google കൃത്യമായി പറയുന്നില്ല, എന്നാൽ കൂടുതൽ നല്ല ഉള്ളടക്കം ഉള്ളത് സഹായിക്കും. മറ്റുള്ളവരുടെ ടെക്സ്റ്റ് പകർത്തരുത്.
- `content/pages/about.md` യും `content/posts/welcome.md` ലെയും `[[EDIT: ...]]` ഭാഗങ്ങൾ നിങ്ങളുടെ സ്വന്തം വാക്കുകളിലേക്ക് മാറ്റുക. `build` അവ ബാക്കിയുണ്ടെങ്കിൽ മുന്നറിയിപ്പ് തരും.
- സ്വന്തം പരസ്യങ്ങളിൽ ക്ലിക്ക് ചെയ്യരുത്, ക്ലിക്ക് ചെയ്യാൻ ആരോടും ആവശ്യപ്പെടരുത് (അക്കൗണ്ട് നിരോധിക്കപ്പെടും).
- Privacy Policy, Disclosure, Terms എന്നിവ **മാതൃകകൾ മാത്രമാണ്, നിയമോപദേശമല്ല.** വായിച്ച് നിങ്ങളുടെ സാഹചര്യത്തിന് ചേർന്നതാക്കുക.
- AdSense, Amazon Associates നിബന്ധനകൾ മാറിക്കൊണ്ടിരിക്കും. അവയുടെ ഔദ്യോഗിക പേജുകൾ ഇടയ്ക്ക് പരിശോധിക്കുക.

## 7. ലൈവ് ആക്കാൻ (Deploy)

### a) Cloudflare Pages (സൗജന്യം, ശുപാർശ)
1. ഈ റിപ്പോ GitHub-ൽ ഉണ്ടാകണം.
2. Cloudflare → Workers & Pages → Create → Pages → GitHub റിപ്പോ തിരഞ്ഞെടുക്കുക.
3. **Build command:** `node build.js`  **Output directory:** `dist`
4. Deploy ചെയ്യുക. ഇനി മുതൽ `data/products.json` എഡിറ്റ് ചെയ്ത് GitHub-ലേക്ക് push ചെയ്താൽ (GitHub വെബ്സൈറ്റിൽ ഫയൽ എഡിറ്റ് ചെയ്താലും മതി) സൈറ്റ് തനിയെ പുതുക്കപ്പെടും.

### b) Netlify
Build command `node build.js`, Publish directory `dist`. ബാക്കി ഒരേ പോലെ.

### Domain
Namecheap, GoDaddy, Cloudflare Registrar തുടങ്ങിയവയിൽ നിന്ന് domain വാങ്ങി, Pages/Netlify-ലെ "Custom domains" ൽ ചേർക്കുക. തുടർന്ന് `site.json` ലെ `url` മാറ്റുക.

## 8. ലൈവ് ആക്കുന്നതിന് മുമ്പുള്ള ചെക്ക്‌ലിസ്റ്റ്

- [ ] `npm run build` ന്റെ ⚠ ലിസ്റ്റ് ശൂന്യമാണ്
- [ ] സാമ്പിൾ ഉൽപ്പന്നങ്ങൾ മായ്ച്ച്, സ്വന്തം ഉൽപ്പന്നങ്ങളും ചിത്രങ്ങളും ചേർത്തു
- [ ] Affiliate ലിങ്കുകൾ നിങ്ങളുടെ ID-യോടെയാണ്, ഓരോന്നും തുറന്ന് ശരിയെന്ന് നോക്കി
- [ ] പേര്, ഇമെയിൽ, domain, ഫോട്ടോ ശരിയാക്കി
- [ ] About, ആദ്യ ലേഖനം സ്വന്തം വാക്കുകളിൽ എഴുതി
- [ ] Privacy, Disclosure, Terms വായിച്ച് ഉറപ്പാക്കി
- [ ] ഫോണിൽ തുറന്ന് search, categories, collections പരീക്ഷിച്ചു
