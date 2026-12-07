INSERT INTO url (id, gid, url, last_updated, edits_pending)
    VALUES (1, '9201840b-d810-4e0f-bb75-c791205f5b24', 'http://musicbrainz.org/', '2011-01-18 16:23:38+00', 0),
           (2, '9b3c5c67-572a-4822-82a3-bdd3f35cf152', 'http://microsoft.com', NOW(), 0),
           (3, '25d6b63a-12dc-41c9-858a-2f42ae610a7d', 'http://zh-yue.wikipedia.org/wiki/%E7%8E%8B%E8%8F%B2', '2011-01-18 16:23:38+00', 0),
           (4, '7bd45cc7-6189-4712-35e1-cdf3632cf1a9', 'https://www.allmusic.com/artist/faye-wong-mn0000515659', NOW(), 0),
           (5, '9b3c5c67-572a-4822-82a3-bdd3f35cf153', 'http://microsoft.fr', '2011-01-18 16:23:38+00', 2),
           (6, '2b5a4c4e-7f0e-4c6a-9a51-5b8f1e3d2a06', 'https://www.metacritic.com/music/the-record/boygenius', NOW(), 0),
           (7, '8e3f1c2d-5a6b-4c7d-9e0f-1a2b3c4d5e07', 'https://idiotsikker.bandcamp.com/', NOW(), 0),
           (8, '3c1d2e4f-6a7b-4c8d-9e0f-2a3b4c5d6e08', 'https://soundcloud.com/glastonburyofficial', NOW(), 0),
           (9, '4d2e3f5a-7b8c-4d9e-8f1a-3b4c5d6e7f09', 'https://www.setlist.fm/setlist/foo-fighters/2014/house-of-blues-new-orleans-la-13cda5b1.html', NOW(), 0),
           (10, '5e3f4a6b-8c9d-4e0f-9a2b-4c5d6e7f8a10', 'https://static.metabrainz.org/irombook/sitar/sitar.png', NOW(), 0),
           (11, '6f4a5b7c-9d0e-4f1a-8b3c-5d6e7f8a9b11', 'https://imslp.org/wiki/Die_Zauberfl%C3%B6te,_K.620_(Mozart,_Wolfgang_Amadeus)', NOW(), 0),
           (12, '1a5b6c7d-8e9f-4a0b-9c1d-2e3f4a5b6c16', 'http://sws.geonames.org/6255147/', NOW(), 0),
           (13, '2b6c7d8e-9f0a-4b1c-8d2e-3f4a5b6c7d17', 'https://www.songkick.com/venues/1141041', NOW(), 0),
           (14, '3c7d8e9f-0a1b-4c2d-9e3f-4a5b6c7d8e18', 'http://www.deezer.com/track/3437226', NOW(), 0),
           (15, '4d8e9f0a-1b2c-4d3e-8f4a-5b6c7d8e9f19', 'http://www.naxos.com/catalogue/item.asp?item_code=8.553162', NOW(), 0);

INSERT INTO area (id, gid, name, type)
    VALUES (100, '5e9f0a1b-2c3d-4e4f-9a5b-6c7d8e9f0a20', 'Test Area', 1);
INSERT INTO link (id, link_type) VALUES (9, 713);
INSERT INTO l_area_url (id, link, entity0, entity1) VALUES (1, 9, 100, 12);

INSERT INTO artist (id, gid, name, sort_name) VALUES (100, 'acd58926-4243-40bb-a2e5-c7464b3ce577', 'Faye Wong', 'Faye Wong');
INSERT INTO link (id, link_type) VALUES (1, 179);
INSERT INTO link (id, link_type) VALUES (2, 283);
INSERT INTO l_artist_url (id, link, entity0, entity1) VALUES (1, 1, 100, 3);
INSERT INTO l_artist_url (id, link, entity0, entity1) VALUES (2, 2, 100, 4);

INSERT INTO event (id, gid, name, comment)
    VALUES (100, '8b6c7d9e-1f2a-4b3c-8d5e-7f8a9b0c1d13', 'Test Event', 'test event comment');
INSERT INTO link (id, link_type) VALUES (6, 811);
INSERT INTO l_event_url (id, link, entity0, entity1) VALUES (1, 6, 100, 9);

INSERT INTO instrument (id, gid, name, comment)
    VALUES (100, '9c7d8e0f-2a3b-4c4d-9e6f-8a9b0c1d2e14', 'Test Instrument', 'test instrument comment');
INSERT INTO link (id, link_type) VALUES (7, 732);
INSERT INTO l_instrument_url (id, link, entity0, entity1) VALUES (1, 7, 100, 10);

INSERT INTO label (id, gid, name, comment)
    VALUES (100, '4f9e8d7c-6b5a-4c3d-8e2f-1a0b9c8d7e65', 'Test Label', 'test label comment');
INSERT INTO link (id, link_type) VALUES (4, 719);
INSERT INTO l_label_url (id, link, entity0, entity1) VALUES (1, 4, 100, 7);

INSERT INTO area (id, gid, name, type)
    VALUES (101, '61d05cc8-d50a-4e69-b889-9cc79e3d00d1', 'Test Place Area', 1);
INSERT INTO place (id, gid, name, comment, area)
    VALUES (100, '6f0a1b2c-3d4e-4f5a-8b6c-7d8e9f0a1b21', 'Test Place', 'test place comment', 101);
INSERT INTO link (id, link_type) VALUES (10, 787);
INSERT INTO l_place_url (id, link, entity0, entity1) VALUES (1, 10, 100, 13);

INSERT INTO artist (id, gid, name, sort_name)
    VALUES (102, 'c10f3d6a-3218-4d14-80c9-f72a6a7cbe77', 'Test Recording Artist', 'Test Recording Artist');
INSERT INTO artist_credit (id, name, artist_count, gid)
    VALUES (102, 'Test Recording Artist', 1, 'ed26c2dd-2a32-431a-a37d-c5ee16bcc588');
INSERT INTO artist_credit_name (artist_credit, artist, name, position, join_phrase)
    VALUES (102, 102, 'Test Recording Artist', 0, '');
INSERT INTO recording (id, gid, name, comment, artist_credit, video)
    VALUES (100, '7a1b2c3d-4e5f-4a6b-9c7d-8e9f0a1b2c22', 'Test Recording', 'test recording comment', 102, TRUE);
INSERT INTO link (id, link_type) VALUES (11, 268);
INSERT INTO l_recording_url (id, link, entity0, entity1) VALUES (1, 11, 100, 14);

INSERT INTO artist (id, gid, name, sort_name)
    VALUES (103, '6928b9ca-2e1d-4f0e-8e9f-48e57688b09b', 'Test Release Artist', 'Test Release Artist');
INSERT INTO artist_credit (id, name, artist_count, gid)
    VALUES (103, 'Test Release Artist', 1, 'ccdd7e3b-755b-4a59-aa24-b37794bb838b');
INSERT INTO artist_credit_name (artist_credit, artist, name, position, join_phrase)
    VALUES (103, 103, 'Test Release Artist', 0, '');
INSERT INTO release_group (id, gid, name, artist_credit)
    VALUES (103, '0efa7f27-4405-4239-8198-177359080b14', 'Test Release', 103);
INSERT INTO release (id, gid, name, comment, artist_credit, release_group)
    VALUES (100, '8b2c3d4e-5f6a-4b7c-8d8e-9f0a1b2c3d23', 'Test Release', 'test release comment', 103, 103);
INSERT INTO link (id, link_type) VALUES (12, 288);
INSERT INTO l_release_url (id, link, entity0, entity1) VALUES (1, 12, 100, 15);

INSERT INTO artist (id, gid, name, sort_name)
    VALUES (101, 'e2103f35-488d-4f94-932c-6d234c696b59', 'Test Release Group Artist', 'Test Release Group Artist');
INSERT INTO artist_credit (id, name, artist_count, gid)
    VALUES (100, 'Test Release Group Artist', 1, 'a1c1e0f2-4b5d-4e1a-9c3b-7d2e6f8a9b10');
INSERT INTO artist_credit_name (artist_credit, artist, name, position, join_phrase)
    VALUES (100, 101, 'Test Release Group Artist', 0, '');
INSERT INTO release_group (id, gid, name, artist_credit, type, comment)
    VALUES (100, '6d4b0f3a-2c1e-4f5b-8a7d-9e0c1b2a3f46', 'Test Release Group', 100, 1, 'test rg comment');
INSERT INTO link (id, link_type) VALUES (3, 94);
INSERT INTO l_release_group_url (id, link, entity0, entity1) VALUES (1, 3, 100, 6);

INSERT INTO series (id, gid, name, comment, type, ordering_type)
    VALUES (100, '7a5b6c8d-0e1f-4a2b-9c4d-6e7f8a9b0c12', 'Test Series', 'test series comment', 1, 1);
INSERT INTO link (id, link_type) VALUES (5, 870);
INSERT INTO l_series_url (id, link, entity0, entity1) VALUES (1, 5, 100, 8);

INSERT INTO work (id, gid, name, comment)
    VALUES (100, '0d8e9f1a-3b4c-4d5e-8f7a-9b0c1d2e3f15', 'Test Work', 'test work comment');
INSERT INTO link (id, link_type) VALUES (8, 274);
INSERT INTO l_url_work (id, link, entity0, entity1) VALUES (1, 8, 11, 100);
