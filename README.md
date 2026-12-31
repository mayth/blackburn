# Blackburn

Blackburn is a clear and responsive theme for [Hugo](//gohugo.io).

## Modification

This theme is originally written by [@yoshiharuyamashita](https://github.com/yoshiharuyamashita). I modified:

* Use `content/posts` instead of `content/post`, including the example site.
* Do not import mathjax in `head`. It is imported in footer (`footer_mathjax.html`).
* Look up `disable_mathjax` parameter using `$.Param` function. This makes able to disable mathjax globally.
* And other changes to features that have been deprecated or changed in the latest version of Hugo.
* Use Pure 3.0.0 instead of 1.0.0.
* Use Font Awesome 7.0.1 instead of 5.15.2.
* Add support for `integrity` and `crossorigin` attributes in custom CSS/JavaScript.
  * Items in `params.custom_{css,js}` can be a map such as: `{url = "path/to/file", integrity = "sha512-...", crossorigin = "anonymous"}`. Otherwise, i.e., if an item is just a plain string, it behaves as before.

The following sections are adapted from the original theme documentation.

---

## Overview

* Based on Yahoo's [Pure CSS](http://purecss.io/) (v3.0.0)
* Fixed sidebar with social links:
  * Twitter
  * GNU social
  * Facebook
  * Weibo
  * Tumblr
  * Instagram
  * Flickr
  * 500px
  * Pinterest
  * YouTube
  * Vimeo
  * Vine
  * SlideShare
  * LinkedIn
  * Xing
  * Reddit
  * Hacker News
  * GitHub
  * GitLab
  * Bitbucket
  * Stack Overflow
  * Server Fault
  * Steam
  * MobyGames
  * Last.fm
  * Discogs
  * Keybase
* Client-side syntax highlighting by [Highlight.js](https://highlightjs.org) (v10.6.0)
* Web analytics by Piwik, Google Analytics, or [GoatCounter](https://www.goatcounter.com/)
* Comments by Disqus or [Commento](https://www.commento.io/)
* Icons by Font Awesome (v7.0.1)

## Demo

* [Demo](http://themes.gohugo.io/themes/blackburn/)
* You can also see it in action on my personal website [here](http://yoshiharuyamashita.com/)

## Screenshots

![screenshot](https://raw.githubusercontent.com/yoshiharuyamashita/blackburn/master/images/screenshot.png)

## Installation

In your Hugo site directory, run:

```shell
$ mkdir themes
$ cd themes
$ git clone https://github.com/yoshiharuyamashita/blackburn.git
```

or download from [here](//github.com/yoshiharuyamashita/blackburn/archive/master.zip).

See [Hugo Quickstart Guide](//gohugo.io/overview/quickstart/) for more information.

## Configuration

This fork requires Hugo 0.173.2 or later. The supported and tested version is 0.173.2.

Templates use the current `layouts/_partials`, `layouts/_shortcodes`, and
`layouts/_views` directories. Override `layouts/_partials/head.html` to customize
the document head. Site-level overrides of the previous directory names should
be moved to the corresponding current paths.

Example config.toml:

```toml
baseurl = "https://www.example.com/" # Make sure to end baseurl with a '/'
locale = "en-us"
title = "Your site title"
# Shown in the side menu
copyright = "&copy; 2016. All rights reserved."
canonifyurls = true
[pagination]
  pagerSize = 10

[taxonomies]
  tag = "tags"
  topic = "topics"

[params]
  author = {name = "Your name"}
  # Shown in the home page
  subtitle = "A Hugo Theme"
  brand = "Blackburn"
  googleAnalytics = "Your Google Analytics tracking ID"
  disqus = "Your Disqus shortname"
  # CSS name for highlight.js
  highlightjs = "androidstudio"
  highlightjs_extra_languages = ["yaml"]
  dateFormat = "02 Jan 2006, 15:04"
  # Include any custom CSS and/or JS files
  # (relative to /static folder)
  custom_css = ["css/my.css"]
  custom_js = ["js/my.js"]

  [params.piwikAnalytics]
    siteid = 2
    piwikroot = "//analytics.example.com/"

[menu]
  # Shown in the side menu.
  [[menu.main]]
    name = "Home"
    pre = "<i class='fa fa-home fa-fw'></i>"
    weight = 1
    identifier = "home"
    url = "/"
  [[menu.main]]
    name = "Posts"
    pre = "<i class='fa fa-list fa-fw'></i>"
    weight = 2
    identifier = "posts"
    url = "/posts/"
  [[menu.main]]
    name = "About"
    pre = "<i class='fa fa-user fa-fw'></i>"
    weight = 3
    identifier = "about"
    url = "/about/"
  [[menu.main]]
    name = "Contact"
    pre = "<i class='fa fa-phone fa-fw'></i>"
    weight = 4
    url = "/contact/"

[params.social]
  # Link your social networking accounts to the side menu
  # by entering your username or ID.

  # SNS microblogging
  twitter = "*"
  gnusocial = "*" # Specify href (e.g. https://quitter.se/yourusername)
  facebook = "*"
  weibo = "*"
  tumblr = "*"

  # SNS photo/video sharing
  instagram = "*"
  flickr = "*"
  photo500px = "*"
  pinterest = "*"
  youtube = "*"
  vimeo = "*"
  vine = "*"
  slideshare = "*"

  # SNS career oriented
  linkedin = "*"
  xing = "*"

  # SNS news
  reddit = "*"
  hackernews = "*"

  # Techie
  github = "yoshiharuyamashita"
  gitlab = "*"
  bitbucket = "*"
  stackoverflow = "*"
  serverfault = "*"

  # Gaming
  steam = "*"
  mobygames = "*"

  # Music
  lastfm = "*"
  discogs = "*"

  # Other
  keybase = "*"
```

## Validation

From the theme directory, run the tests with Python 3, Hugo, and Node.js:

```sh
python3 -m unittest discover -s tests -v
node --test tests/test_menus.cjs
```

The tests build an isolated site without fetching external assets. They cover
pagination, archives, taxonomies, RSS, shortcodes, optional integrations, and
custom asset attributes in production and development environments. They also
check that highlighting waits for deferred scripts. The JavaScript tests use a
small DOM fixture to verify arrow-key navigation and Escape behavior.

To build the example site:

```sh
hugo --source exampleSite --themesDir ../.. --destination public --panicOnWarning
```


## [Add hugo contact form](https://fabform.io/a/hugo-contact-form)

  ```
 <form action="https://fabform.io/f/{form-id}" method="post">
  <label for="email">Your Email</label>
  <input name="email" type="email">
  <button type="submit">Submit</button>
 </form>
```

## Usage

* Write Markdown files in `content/posts`
* The `/posts/` page lists posts by year. Other sections display paginated summaries.
* Add fixed pages (e.g., about.md) to the side menu by defining them under `[menu]` in the config.toml:

```toml
[[menu.main]]
  name = "About"
  pre = "<i class='fa fa-user fa-fw'></i>"
  weight = 2
  identifier = "about"
  url = "/about/"
```

* Override the theme by linking to custom CSS files or URLs:

```toml
[params]
  custom_css = ["css/my.css"]
```

* Add new behaviours by linking to custom JS files or URLs:

```toml
[params]
  custom_js = ["js/my.js", "https://cdnjs.cloudflare.com/ajax/libs/zooming/1.4.2/zooming.min.js"]
```

## Shortcodes

### pure_table
```
{{< pure_table
  "columnName1|columnName2|...|columnName99"
  "dataValue1|dataValue2|...|dataValue99"
  "dataValue1|dataValue2|...|dataValue99"
  "dataValue1|dataValue2|...|dataValue99"
  "... and so on"
>}}
```

where each positional parameter is separated by the vertical bar (i.e., |). The resulting `<table>` is set to have `class="pure-table pure-table-striped"`.

### fluid_imgs

```
{{< fluid_imgs
  "class|src|alt"
  "class|src|alt"
  "... and so on"
>}}
```

where each positional parameter is separated by the vertical bar (i.e., |).

- `class`: specifies a Pure CSS unit class name (**required**)
- `src`: specifies the URL of an image (**required**)
- `alt`: specifies an alternate text for an image (optional)

See [here](http://yoshiharuyamashita.com/post/hugo-shortcode-to-show-multiple-images/) for examples.

### fluid_img (obsolete)

#### Positional

```
{{% fluid_img "/path/to/img" %}}
```

#### Named

```
{{% fluid_img class="pure-u-1-2" src="/path/to/img" alt="img description" %}}
{{% fluid_img class="pure-u-1-3" src="/path/to/img" caption="img description" %}}
```

* `class`, `alt` and `caption` are optional.
* See [Pure CSS Grids](http://purecss.io/grids/) for possible `class` values.

## License

* [MIT](//opensource.org/licenses/MIT)
