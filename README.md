<div align="center">
    <img src="static/images/toka-logo.svg" alt="ToKa Fitness logo">
    <h3>Year 2 Exe-Coll Mock</h3>
</div>

ToKa Fitness is a fitness web app built with Flask and SQLite. Users can make workout and meal plans, track their goals, post in a community and manage a membership.

## Pages

- **Overview** - a dashboard showing your goals and progress
- **My Plans** - create and edit workout and meal plans
- **Community** - make posts, reply, share and sort posts by category
- **Accessibility** - larger text, an easier reading font and background tints, saved across the site
- **Membership** - Free and ToKa Plus plans, with a checkout and manage subscription page
- **Accounts** - sign up, log in and a profile page for each user

## Running it

Install pip requirements and start main.py, page runs on localhost:5000

If database.db doesnt exist database.py will make one. If you use the one in this repo you can use login:
user: jack
pass: test

## Justifications

As apposed to the (i believe) jinja reuseable elements we learnt a bit ago i used js HTMLElement classes as this is what i've used before and know better. In my opinion they're simply better as well as it expands from the HTMLElement class we have a lot more freedom on styling and functionality.

In early versions, i have still stuck with using Lorem Ipsum for now im trying to replicate the design as close as possible instead of trying to fill out unneccesary information. At the end some pages still have Lorem Ipsum around the place, i didnt get around to filling them all in.

`docs/` contains the files for Task 1 these are here to have in a easy to access place so i can reffer back to them