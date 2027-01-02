# Sources

Each idea is written here in our own words, with a link to where it can be read in full.

## Who the method comes from

- Ryan Singer, Basecamp, *Shape Up*: decide what the problem is worth first, write down what is out, and near the end compare with what people have today. Chapters 3, 6 and 14: https://basecamp.com/shapeup/1.2-chapter-03, https://basecamp.com/shapeup/1.5-chapter-06, https://basecamp.com/shapeup/3.5-chapter-14
- Jason Fried and David Heinemeier Hansson, *Getting Real*: build fewer features and do them properly, because every yes drags in screens, tests, help and promises. https://basecamp.com/gettingreal/05.1-half-not-half-assed and https://basecamp.com/gettingreal/05.4-hidden-costs
- Caroline Jarrett and Gerry Gaffney, *Forms that Work*: for each question, who uses the answer and for what. "Might need it" comes out. https://www.uxmatters.com/mt/archives/2010/06/the-question-protocol-how-to-make-sure-every-form-field-is-necessary.php
- The Carer's Allowance team removed 170 questions, 49%, by testing with users and challenging how the policy had been read. https://gds.blog.gov.uk/2014/11/28/simpler-carers-allowance-digital-service-now-live/
- Jason Cohen, WP Engine: release something small that is finished, and not an early piece of something big. Would it still be good if nobody touched it again? https://longform.asmartbear.com/slc/
- Martin Fowler on building ahead of need: imagine adding it later, and if that costs little more, wait. https://martinfowler.com/bliki/Yagni.html
- Des Traynor, Intercom: making something optional hides the complexity without removing it. https://www.intercom.com/blog/product-strategy-means-saying-no
- Elon Musk: question each requirement, delete, and only then simplify, speed up or automate (read second hand). https://muskwiki.com/wiki/engineering-algorithm/

Studies behind it. In eight experiments people often overlooked taking something away unless they were prompted (Adams and others, *Nature*, 2021, https://www.nature.com/articles/s41586-021-03380-y). Only about a third of ideas tested at Microsoft improved what they were meant to (https://ai.stanford.edu/~ronnyk/ExPThinkWeek2009Public.pdf).

Don't quote "64% of features are rarely or never used" (four internal applications, https://www.mountaingoatsoftware.com/agile/are-64-of-features-really-rarely-or-never-used), or "more choice puts people off" (fifty experiments, average effect about nil, https://scheibehenne.com/ScheibehenneGreifenederTodd2010.pdf).

## When cutting went wrong

- Boeing had the MCAS flight-control system left out of the 737 MAX crew manual, one of several failures behind two crashes. Danger stays in. https://democrats-transportation.house.gov/imo/media/doc/final_boeing_737_max_report1.pdf
- Sonos replaced its app in May 2024 before the new one had sleep timers, queue editing and some of the accessibility of the old one. Match first, then replace. https://arstechnica.com/gadgets/2024/07/pained-by-having-let-you-down-sonos-apologizes-for-app-failures/
- J.C. Penney dropped most coupons and sales for plain prices and lost about a quarter of its sales in a year. Customers had valued them. https://www.cnbc.com/2013/05/01/jc-penney-were-sorry-now-come-back-and-shop.html
- Knight Capital meant to delete old trading code and missed one of eight servers. A release reused its switch, and 45 minutes of stray orders ended up costing it over $460m. Check that a removed thing is gone everywhere. https://www.sec.gov/files/litigation/admin/2013/34-70694.pdf
