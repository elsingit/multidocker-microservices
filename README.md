I knew a bit about Docker and docker-compose, as I had used it in the advanced backend course. I also had a vague understanding of databases and REST APIs beforehand. I have commented some parts of this project as a reminder for myself what something does; if I was doing this as a group work, I would have commented differently.

Creating several dockerfiles was something completely new to me. I learned about internal and public networks, how containers reach each other by service name and what survives the down command. It was interesting to make the folders interact with each other. I pushed to git a bit conservatively as I did not want to push broken code if it could be avoided, but I was actually struggling and going back-and-forth quite a bit.

API gateways were a struggle. Implementing both an internal and external network took me a while. Most time I spent with the blocklist logic. I had trouble figuring out things such as how to put SQL in proper parameter syntax so that it got executed properly and how to implement the IP blocking.

Implementing logic into right places felt easy; a good architecture plan helped there. I was hardly ever lost about which file to put specific implementation logic in.

I did not remember to track my hours, but I'd guesstimate I spent around 20-25 hours.

If I had to re-design, I would at the very least take a second look on the database and not hard-code credentials. I might also do routing differently. Most importantly, I would make sure this code would pass all the tests, but I ran out of time.

Screenshots:
https://tuni-my.sharepoint.com/:f:/g/personal/elsi_hakkinen_tuni_fi/IgAq19fxi4LRSKlUemYAYm6JASVwfFVgXDe5PBPybiEc2YU?e=NFyXwl