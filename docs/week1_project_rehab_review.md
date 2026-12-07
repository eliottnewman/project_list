# 第一周项目复健手册：Debian、SSH、Docker、Compose 与 Nginx

> 复习日期：2026-12-07\
> 目标：把第一周学过的基础运维流程重新独立做一遍，形成以后可以查阅、复用的操作手册。\
> 原则：**先理解并复现已经学过的内容，不在本手册里扩展新知识。**

------------------------------------------------------------------------

## 0. 本周复习结论

这次复现说明：不是所有内容都需要从头学，主要问题集中在"记不住配置文件应该怎么写"和"遇到异常时不知道从哪一层检查"。

### 已经能够完成或基本掌握

-   Debian 基础环境可以正常使用。

-   第一阶段的基础操作完成得比较顺利。

-   能够使用 Docker 查看容器、查看容器状态，并删除测试容器。

-   能够写出 Docker Compose 文件的大致结构。

-   已经实际运行过 WordPress 与 MySQL 容器。

-   能够使用 `docker exec` 进入容器执行命令。

-   能够通过容器内的 DNS 查询验证 Compose 服务名解析。例如：

    ``` bash
    docker exec docker-day4_wordpress_1 getent hosts db
    docker exec docker-day4_wordpress_1 getent hosts wordpress
    ```

    能解析出容器 IP，说明相关容器在同一个 Docker
    网络中，并且服务名解析正常。

### 当前最需要补强的部分

  ----------------------------------------------------------------------------------------------------------
  优先级                  薄弱点                  复习目标
  ----------------------- ----------------------- ----------------------------------------------------------
  高                      SSH Ed25519 密钥流程    能解释公钥、私钥、`authorized_keys` 的关系，并独立完成配置

  高                      `compose.yaml`          不照抄也能写出 WordPress + MySQL 的基本结构

  高                      `.env`                  知道变量放在哪里、Compose 如何引用、为什么不应提交真实密码

  高                      `.gitignore`            能写出忽略 `.env` 等敏感或无须版本管理的文件的规则

  高                      配置文件排错            先检查配置、状态和日志，不要盲目修改

  中                      Docker 容器状态         分清 `Created`、`Up`、`Exited` 等状态意味着什么

  中                      Docker 网络             能检查网络、容器是否加入网络、服务名是否能解析

  中                      Nginx 配置与请求路径    能说清浏览器请求如何到达容器内的应用

  中                      HTTPS / GitHub          按照本周原有流程复现；遇到环境问题时先记录，不要偏离主线
  ----------------------------------------------------------------------------------------------------------

------------------------------------------------------------------------

## 1. Debian 与 SSH

### 1.1 更新系统与检查环境

``` bash
sudo apt update
sudo apt upgrade
```

常用检查：

``` bash
whoami
hostname
ip a
df -h
free -h
```

用途：

-   `whoami`：当前用户。
-   `hostname`：主机名。
-   `ip a`：查看网络接口与 IP。
-   `df -h`：查看磁盘空间。
-   `free -h`：查看内存。

### 1.2 Ed25519 密钥的关系

SSH 密钥认证涉及三个关键对象：

-   **私钥**：保存在客户端，不能发送给服务器，也不能上传到 GitHub。
-   **公钥**：放到服务器上，用于验证客户端的身份。
-   **`authorized_keys`**：服务器端保存允许登录的公钥列表。

记忆方式：

> 私钥留在自己手里；公钥交给服务器；服务器用 `authorized_keys`
> 判断是否允许对应密钥登录。

### 1.3 生成密钥

在客户端执行：

``` bash
ssh-keygen -t ed25519 -C "your_comment"
```

常见默认文件：

``` text
~/.ssh/id_ed25519       # 私钥
~/.ssh/id_ed25519.pub   # 公钥
```

查看公钥：

``` bash
cat ~/.ssh/id_ed25519.pub
```

注意：只复制 `.pub` 公钥内容。不要把没有 `.pub` 后缀的私钥发给别人。

### 1.4 将公钥配置到服务器

服务器端需要将客户端公钥内容写入：

``` text
~/.ssh/authorized_keys
```

常见权限要求：

``` bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

如果 SSH 密钥登录失败，按顺序检查：

1.  客户端是否使用了正确的私钥。
2.  服务器的 `authorized_keys` 中是否存在对应公钥。
3.  `~/.ssh` 和 `authorized_keys` 权限是否正确。
4.  用户名、服务器地址、SSH 端口是否正确。
5.  SSH 服务是否正常运行。

不要一遇到登录失败就反复生成新密钥。先确认密钥放置位置、用户和权限。

------------------------------------------------------------------------

## 2. Docker 基础操作

### 2.1 常用命令

``` bash
docker version
docker info
docker images
docker ps
docker ps -a
docker run
docker stop <容器名或ID>
docker start <容器名或ID>
docker rm <容器名或ID>
docker logs <容器名或ID>
docker exec -it <容器名或ID> sh
```

用途：

  命令              作用
  ----------------- ----------------------------------------
  `docker ps`       查看正在运行的容器
  `docker ps -a`    查看所有容器，包括已停止或未启动的容器
  `docker images`   查看本地镜像
  `docker logs`     查看容器日志
  `docker exec`     在运行中的容器内执行命令
  `docker stop`     停止容器
  `docker start`    启动已存在的容器
  `docker rm`       删除容器

### 2.2 容器状态不要混淆

-   `Up`：容器正在运行。
-   `Exited`：容器已经退出。
-   `Created`：容器对象已经创建，但尚未成功启动运行。

复习时曾遇到一个状态为 `Created` 的 Nginx
测试容器。看到这个状态时，不应直接判断 Nginx 已经运行。先检查：

``` bash
docker ps -a
docker logs <容器名或ID>
```

再根据实际报错判断原因。

### 2.3 排错的基本顺序

``` bash
docker ps -a
docker logs <容器名或ID>
docker inspect <容器名或ID>
```

如果容器正在运行，再进入容器检查：

``` bash
docker exec -it <容器名或ID> sh
```

不要把"容器存在"当成"应用正常"。容器状态、日志和应用实际响应是不同层面的检查。

------------------------------------------------------------------------

## 3. Docker Compose：WordPress + MySQL

这是第一周的重点。需要真正掌握三个文件之间的关系：

``` text
项目目录/
├── compose.yaml
├── .env
└── .gitignore
```

-   `compose.yaml`：描述要运行哪些服务、使用什么镜像、端口、网络、卷和环境变量。
-   `.env`：保存 Compose 文件引用的变量值。
-   `.gitignore`：告诉 Git 哪些文件不需要纳入版本管理。

### 3.1 `compose.yaml` 通用基础模板

下面是 WordPress + MySQL 的基础示例。它用于理解 Compose
的结构；实际使用时，变量名称必须与 `.env` 中保持一致。

``` yaml
services:
  db:
    image: mysql:8.0
    restart: always
    environment:
      MYSQL_DATABASE: ${MYSQL_DATABASE}
      MYSQL_USER: ${MYSQL_USER}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD}
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
    volumes:
      - db_data:/var/lib/mysql

  wordpress:
    image: wordpress:latest
    restart: always
    ports:
      - "8080:80"
    environment:
      WORDPRESS_DB_HOST: db:3306
      WORDPRESS_DB_NAME: ${MYSQL_DATABASE}
      WORDPRESS_DB_USER: ${MYSQL_USER}
      WORDPRESS_DB_PASSWORD: ${MYSQL_PASSWORD}
    depends_on:
      - db

volumes:
  db_data:
```

理解重点：

-   `services`：定义服务。
-   `db`、`wordpress`：服务名，也是 Compose 网络中的服务发现名称。
-   `image`：服务使用的镜像。
-   `ports`：主机端口与容器端口的映射。`8080:80` 表示主机的 8080
    端口映射到容器的 80 端口。
-   `environment`：向容器传递环境变量。
-   `volumes`：将数据保存在容器生命周期之外，避免仅依赖容器可写层。
-   `depends_on`：声明启动依赖关系；它本身不等于数据库已经完成初始化并可以接受连接。

**容易写错的地方：**

1.  YAML 使用缩进表达层级，建议统一使用空格，不要混用 Tab。
2.  `services` 下的服务必须保持相同缩进层级。
3.  顶层的 `volumes` 与 `services` 对齐。
4.  `${变量名}` 必须能在环境变量或 `.env` 中找到对应值。
5.  `WORDPRESS_DB_HOST` 中的 `db` 必须与数据库服务名一致。

### 3.2 `.env` 通用模板

在 `compose.yaml` 同一目录创建 `.env`：

``` dotenv
MYSQL_DATABASE=wordpress
MYSQL_USER=wp_user
MYSQL_PASSWORD=change_this_password
MYSQL_ROOT_PASSWORD=change_this_root_password
```

规则：

-   一行一个 `变量名=值`。
-   通常不需要在等号两边添加空格。
-   Compose 文件通过 `${变量名}` 读取这些值。
-   `.env` 中的变量名必须和 Compose 文件完全一致。
-   示例密码只用于演示，实际部署应换成自己的强密码。

可以用下面的命令检查 Compose 是否能正确解析配置：

``` bash
docker compose config
```

如果变量没有正确读取，优先检查：

1.  当前终端是否位于项目目录。
2.  `.env` 是否与 `compose.yaml` 在同一目录。
3.  文件名是否真的叫 `.env`，而不是 `.env.txt`。
4.  变量名是否拼写一致。
5.  Compose 文件中的 `${...}` 是否写对。

### 3.3 `.gitignore` 通用模板

在项目目录创建 `.gitignore`：

``` gitignore
# Environment variables and secrets
.env
.env.*

# Allow a safe example template to be committed
!.env.example

# Logs
*.log

# Temporary files
*.tmp
```

说明：

-   `.env`：通常包含密码等配置，不应提交到公开仓库。
-   `.env.*`：忽略其他环境变量文件。
-   `!.env.example`：例外规则，允许提交不含真实密码的示例模板。
-   `*.log`：忽略日志文件。
-   `*.tmp`：忽略临时文件。

如果准备给别人使用，可以复制一份
`.env.example`，把里面的密码改成占位符或空值，再提交示例文件：

``` dotenv
MYSQL_DATABASE=wordpress
MYSQL_USER=wp_user
MYSQL_PASSWORD=replace_me
MYSQL_ROOT_PASSWORD=replace_me
```

**重要：** `.gitignore` 只影响尚未被 Git 跟踪的文件。如果 `.env`
已经被提交过，单纯添加忽略规则不会自动把它从 Git
历史或跟踪列表中移除。不要把真实密码提交到仓库。

### 3.4 启动、检查与停止

在项目目录执行：

``` bash
docker compose config
docker compose up -d
docker compose ps
docker compose logs
```

查看单个服务日志：

``` bash
docker compose logs wordpress
docker compose logs db
```

停止并移除容器、网络：

``` bash
docker compose down
```

如果需要保留数据库数据，不要随意删除命名卷。`docker compose down -v`
会额外删除 Compose 管理的卷，可能导致数据库数据丢失。

### 3.5 理解 Compose 网络与服务名

Compose 通常会为项目创建网络。同一网络中的服务可以通过服务名互相访问。

例如：

``` text
WordPress 容器  --->  db:3306  --->  MySQL 容器
```

这里的 `db` 是数据库服务名，不是主机 IP。

复习时使用过：

``` bash
docker network ls
docker exec docker-day4_wordpress_1 getent hosts db
docker exec docker-day4_wordpress_1 getent hosts wordpress
```

如果 `getent hosts db` 返回一个 IP，说明容器内可以解析 `db` 这个名称。

如果服务名无法解析，检查：

``` bash
docker network ls
docker inspect <容器名或ID>
docker compose ps
```

重点确认两个容器是否连接到预期的同一个网络，以及 Compose
服务名是否写对。

------------------------------------------------------------------------

## 4. Nginx：本周需要记住的核心

Nginx 在本周的流程中承担 Web 服务或反向代理入口的角色。

需要能说清楚：

-   用户访问的是哪个地址和端口？
-   请求先到达哪一个服务？
-   Nginx 将请求转发到哪里？
-   目标服务是否正在运行？
-   Nginx 配置是否正确加载？

常用检查思路：

``` bash
docker ps -a
docker logs <nginx容器名或ID>
```

如果 Nginx 在容器中运行，可以进入容器检查配置：

``` bash
docker exec -it <nginx容器名或ID> sh
```

本周复习的重点不是背诵大量 Nginx
指令，而是能沿着请求路径检查：**端口映射 → Nginx 容器 → 代理目标 →
后端应用**。

------------------------------------------------------------------------

## 5. HTTPS 与 GitHub

HTTPS 和 GitHub 属于第一周流程的后半部分。复习时如果前面的 Docker
Compose 主线还不稳定，应先确保 WordPress + MySQL
可以正常运行，再回到这部分。

### Git 提交前检查

``` bash
git status
git add .
git status
git commit -m "Add Docker Compose project"
```

提交前特别检查：

-   `.env` 是否被意外加入暂存区。
-   是否包含私钥、密码、令牌等敏感内容。
-   `compose.yaml` 是否可以正常解析。
-   README 是否说明项目用途和启动方式。

`.gitignore` 是预防误提交的一道规则，不是密码管理工具。提交前仍然要检查
`git status`。

------------------------------------------------------------------------

## 6. 遇到问题时的排查流程

不要一看到报错就同时改多个文件。先定位问题属于哪一层。

  ----------------------------------------------------------------------------------------------------
  层级                    要确认的问题                           常用检查
  ----------------------- -------------------------------------- -------------------------------------
  系统                    磁盘、内存、网络是否正常？             `free -h`、`df -h`、`ip a`

  Docker                  Docker 是否可用？容器是否存在？        `docker version`、`docker ps -a`

  容器                    容器是否启动？为什么退出？             `docker logs`、`docker inspect`

  网络                    容器是否在同一网络？服务名能否解析？   `docker network ls`、`getent hosts`

  配置                    Compose 文件和变量是否正确？           `docker compose config`

  应用                    WordPress / MySQL / Nginx              `docker compose logs`
                          本身是否报错？                         
  ----------------------------------------------------------------------------------------------------

### 推荐的固定排查顺序

1.  先看当前目录和文件是否正确：

    ``` bash
    pwd
    ls -la
    ```

2.  检查 Compose 配置：

    ``` bash
    docker compose config
    ```

3.  查看容器状态：

    ``` bash
    docker compose ps
    docker ps -a
    ```

4.  查看相关服务日志：

    ``` bash
    docker compose logs
    ```

5.  检查网络和服务名解析。

6.  根据证据只修改一个问题，再重新验证。

### 错误记录模板

每次遇到问题，记录下面几项：

``` text
问题现象：
执行的命令：
完整报错：
我认为问题属于哪一层：
我检查了什么：
最终原因：
解决方法：
如何验证已经修复：
```

记录原始报错很重要。只写"配置错误"或"网络有问题"，以后很难复盘。

------------------------------------------------------------------------

## 7. 本次复习后的个人补强清单

下次复习时，不要只看文档。先遮住示例，自己写一遍，再用命令验证。

### 第一优先级：配置文件默写

-   [ ] 不看资料，解释 Ed25519 公钥、私钥和 `authorized_keys` 的关系。
-   [ ] 不看资料，写出 SSH 密钥生成命令。
-   [ ] 不看资料，写出 `compose.yaml` 的
    `services`、`environment`、`ports`、`volumes` 基本结构。
-   [ ] 不看资料，写出 `.env`，并保证变量名与 Compose 文件一致。
-   [ ] 不看资料，写出 `.gitignore`，正确忽略 `.env`。
-   [ ] 能解释为什么 `.env` 不应提交到 GitHub。

### 第二优先级：独立运行和检查

-   [ ] 独立启动 WordPress + MySQL。
-   [ ] 使用 `docker compose ps` 检查服务状态。
-   [ ] 使用 `docker compose logs` 找到服务报错。
-   [ ] 进入 WordPress 容器执行 `getent hosts db`。
-   [ ] 能解释 `db` 为什么可以作为数据库主机名。
-   [ ] 停止项目后，能说明容器、网络和数据卷分别是什么。

### 第三优先级：请求路径与交付

-   [ ] 能用自己的话解释 Nginx 在请求链路中的位置。
-   [ ] 能检查 Nginx 容器状态和日志。
-   [ ] Git 提交前检查 `.env` 和其他敏感文件。
-   [ ] 仓库中保留可供他人理解的配置示例和启动说明。

------------------------------------------------------------------------

## 8. 建议的复习验收标准

第一周真正复习完成，不以"看懂了文档"为标准，而以能否独立完成以下任务为标准：

1.  在 Debian 12 中检查系统环境。
2.  说明并完成 SSH Ed25519 密钥配置。
3.  检查 Docker 环境并运行容器。
4.  独立创建 `compose.yaml`、`.env` 和 `.gitignore`。
5.  使用 Compose 启动 WordPress + MySQL。
6.  检查容器状态、日志、网络和服务名解析。
7.  说明 Nginx 在请求链路中的作用。
8.  检查 Git 提交内容，避免提交敏感信息。

如果某一步需要查阅文档，不代表失败。需要区分的是：

-   **能独立完成**：不看资料即可操作，并能解释原因。
-   **能查阅完成**：知道要查什么，能找到正确配置并验证。
-   **尚未掌握**：不知道从哪里开始，或无法判断结果是否正确。

下一轮复习的目标，是把"尚未掌握"变成"能查阅完成"，再逐步变成"能独立完成"。

------------------------------------------------------------------------

## 9. 本周核心记忆

``` text
SSH：
私钥留在客户端；公钥放到服务器；authorized_keys 控制允许登录的公钥。

Docker：
镜像是运行容器的基础；容器状态不等于应用状态；日志是排错的重要依据。

Compose：
compose.yaml 定义服务；
.env 提供变量值；
.gitignore 防止不需要提交的文件进入 Git。

网络：
同一个 Compose 网络中的服务可以通过服务名互相访问；
WordPress 连接数据库时使用 db:3306，而不是随意填写容器 IP。

排错：
先检查配置，再看状态和日志；
按系统、Docker、容器、网络、配置、应用分层定位；
一次只改一个问题，并验证结果。
```

**复习原则：先独立尝试，再查文档；先定位问题，再修改配置；不为了"看起来更完整"而提前加入本周没有学过的内容。**
